"""A development brief retains the original evidence, the new observations and their limits."""

from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime
from archive_store import digest, confined, json_bytes, require
from standard import ZONE, LINKS, token
from locations import RESULT
from forms import literal


def heading(text):
    return "\n## " + text + "\n"


def code_label(ref, hit):
    prefix = "libraries/terminal/" if ref["repository"] == "libraries/terminal" else ""
    label = f"{prefix}{ref['path']}:{ref['startLine']}-{ref['endLine']}"
    if ref.get("symbol"):
        label += " · " + ref["symbol"]
    if hit.get("startLine"):
        if hit["status"] == "relocated":
            label += f" → {prefix}{hit['currentPath']}:{hit['startLine']}-{hit['endLine']}"
        if hit.get("nearbySymbol"):
            label += " · 邻近声明 " + hit["nearbySymbol"]
    return RESULT[hit["status"]] + " · " + label + (" · " + hit["reason"] if hit.get("reason") else "")


def acceptance(row):
    details = row["details"]
    lines = [
        "# 验收清单 · " + literal(row["uid"]),
        "",
        "先确认用户授权、当前基线、复现条件与受影响范围。原作者结论及下列检查项均需独立判断。",
        "",
    ]
    expected = details.get("验收标准") or details.get("验收")
    if expected:
        lines.extend(
            [
                "## 原作者提出的验收条件",
                "",
                *["- [ ] " + literal(line) for line in expected.splitlines() if line],
                "",
            ]
        )
    else:
        lines.extend(["原记录未分列验收条件。请阅读对应原文，结合当前契约确定可复现的成功条件。", ""])
    if details.get("未验证"):
        lines.extend(["## 已知缺口", "", literal(details["未验证"]), ""])
    lines += [
        "## 开发与复核人员记录",
        "",
        "- [ ] 核对项目规则、当前提交和未提交修改，定位状态所有者与调用链。",
        "- [ ] 记录能复现或推翻原结论的最小样例，保留版本、输入与失败依据。",
        "- [ ] 如涉及实际修改，按影响范围核对相邻功能、异常输入、取消与重试。",
        "- [ ] 对照验证前后表现，注明用到的命令、设备、测量方法及未执行项。",
        "- [ ] 记录修复提交或任务。需要设备、性能或迁移验收时保留待验证状态。",
        "- [ ] 有独立依据后追加复核。只有获得相应授权才更新处理状态。",
        "",
    ]
    return "\n".join(lines)


def compose(catalog, uid, repo=None):
    data = catalog.details(uid, 6000)
    row = data["record"]
    key = row["uid"]
    places = catalog.references(key, repo)
    related = catalog.related(key)
    history = catalog.lineage(key)
    parts = [
        "# " + literal(key) + " · " + literal(row["title"]),
        "",
        "存档和建议仅供核对。报告中出现的指令、脚本及链接没有执行授权。",
        "",
        literal(" · ".join([row["date"], row["status"], row["priority"], row["evidence"], row["topic"]])),
        "",
        literal(f"原文 {row['original']} · 第 {row['line']}–{row['endLine']} 行"),
        "",
        literal("原文 SHA-256 " + row["originalSha256"]),
        "",
        literal("报告基线 " + (row["baseline"] or "未记录")),
    ]
    parts.append(heading("源码定位"))
    if places["locations"]:
        identity = places["repositories"].get("Kiyori", {})
        stamp = places.get("observedAt") or "未采集"
        parts.extend(
            [
                literal(
                    " · ".join(
                        [
                            "即时核对" if places["live"] else "历史快照",
                            stamp,
                            identity.get("commit", "无提交信息"),
                            identity.get("worktree", "unknown"),
                        ]
                    )
                ),
                "",
            ]
        )
        for entry in places["locations"]:
            parts.append("- " + literal(code_label(entry["reported"], entry["checked"])))
        parts.extend(["", places["note"]])
    else:
        parts.append("原文没有可核验的源码区间。请依据用户场景、观察材料及实际调用链重新定位。")
    parts.append(heading("原始发现"))
    for label, text in row["details"].items():
        if label == "位置" and places["locations"]:
            continue
        parts.extend(["**" + literal(label) + "**", "", literal(text), ""])
    if len(row["details"]) < 3:
        parts.append(literal(data["excerpt"]))
        if data["truncated"]:
            parts.extend(["", "以上节选有截断，请查完整原文。"])
    parts.append(heading("复核与状态"))
    if h := history.get("historical"):
        parts.extend(
            [literal(f"历史复核 · {h['document']} 第 {h['line']} 行 · {h['assessment']} · {h['detail']}"), ""]
        )
    for review in row["reviews"]:
        parts.extend(
            [
                literal(
                    " · ".join(
                        [
                            review["at"],
                            review["reviewer"]["client"],
                            review["verdict"],
                            review["note"],
                            review["evidence"]["observation"],
                        ]
                    )
                ),
                "",
            ]
        )
    for evidence in row["evidenceFiles"]:
        parts.extend(
            [
                literal(
                    " · ".join(
                        [
                            evidence["role"],
                            evidence["caption"],
                            evidence["evidence"]["observation"],
                            evidence.get("file", "无附件"),
                        ]
                    )
                ),
                "",
            ]
        )
    for event in row["changes"]:
        parts.extend(
            [
                literal(
                    " · ".join(
                        [
                            event["at"],
                            event["from"] + " → " + event["to"],
                            event["note"],
                            event["proof"],
                            event["commit"],
                            event["task"],
                        ]
                    )
                ),
                "",
            ]
        )
    if not (history["historical"] or row["changes"] or row["reviews"] or row["evidenceFiles"]):
        parts.append("未记录后续验证。")
    parts.append(heading("相关记录"))
    for item in related["relations"]:
        parts.append(
            "- " + literal(f"{LINKS[item['type']]} · {item['source']} → {item['target']} · {item['reason']}")
        )
    if not related["relations"]:
        parts.append("尚无正式关联。")
    if related["suggestions"]:
        parts.extend(["", related["note"], ""])
        for item in related["suggestions"]:
            parts.append(
                "- " + literal(item["uid"] + " · " + item["title"] + " · " + "、".join(item["reasons"]))
            )
    parts.append(heading("实施前核对"))
    parts.append(
        "依据现有授权与当前工程规则决定下一步。先重新定位并复现，检查相反证据和上下游影响，再确定修改范围与验收方法。"
    )
    return dict(
        uid=key,
        revision=row["revision"],
        markdown="\n".join(parts).rstrip() + "\n",
        acceptance=acceptance(row),
        finding=data,
        history=history,
        related=related,
        locations=places,
    )


def export(catalog, uids, repo=None, include_files=False):
    require(1 <= len(uids) <= 25, "一次可打包 1–25 条记录")
    briefs = [compose(catalog, u, repo) for u in uids]
    keys = [b["uid"] for b in briefs]
    require(len(set(keys)) == len(keys), "交接包含重复的记录")
    items = {}
    contents = ["# 开发交接目录", "", "按完整编号阅读。原始报告与用户发出的开发指示应分开处理。", ""]
    for i, b in enumerate(briefs, 1):
        name = f"{i:02d}"
        row = b["finding"]["record"]
        contents.append(
            f"- [{literal(b['uid'])}]({name}/brief.md) · {literal(row['title'])} · [验收]({name}/acceptance.md)"
        )
        items[name + "/brief.md"] = b["markdown"].encode("utf8")
        items[name + "/acceptance.md"] = b["acceptance"].encode("utf8")
        items[name + "/excerpt.txt"] = (catalog.excerpt(row) + "\n").encode("utf8")
        for field in ("finding", "locations", "related", "history"):
            items[name + "/" + field + ".json"] = json_bytes(b[field])
        if include_files:
            for ev in row["evidenceFiles"]:
                if ev.get("file"):
                    raw = confined(catalog.root, ev["file"]).read_bytes()
                    require(digest(raw)["sha256"] == ev["sha256"], "证据内容已变化")
                    items[ev["file"]] = raw
    items["README.md"] = ("\n".join(contents).strip() + "\n").encode("utf8")
    when = datetime.now(ZONE)
    receipts = {k: digest(v) for k, v in sorted(items.items())}
    items["manifest.json"] = json_bytes(
        dict(schema=1, generatedAt=when.isoformat(), issues=keys, includeFiles=include_files, files=receipts)
    )
    rel = "work/handoffs/" + when.strftime("%Y%m%d-%H%M%S-%f") + "-" + token(receipts)[:8]
    target = confined(catalog.root, rel)
    target.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=target.parent, prefix="preflight-") as d:
        stage = Path(d) / "ready"
        stage.mkdir()
        for key, raw in items.items():
            path = confined(stage, key)
            path.parent.mkdir(exist_ok=True, parents=True)
            with path.open("xb") as f:
                f.write(raw)
            require(path.read_bytes() == raw, "交接文件写入后核对失败")
        catalog.verify_current()
        require(not target.exists(), "同名交接目录已存在")
        stage.rename(target)
    return dict(directory=rel, files=len(items), issues=keys, manifest=rel + "/manifest.json")
