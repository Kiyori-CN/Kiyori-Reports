"""Read the frozen December audit tables without counting their rollups as new findings."""

from collections import Counter
import re

from archive_store import require
from findings import lines, reader_path


def tables(data, name):
    section = None
    for number, line in enumerate(lines(data, name), 1):
        if line.startswith("## "):
            section = line.split()[1].rstrip(".")
        if line.startswith("|") and line.endswith("|"):
            cells = [v.strip().replace(r"\|", "|") for v in re.split(r"(?<!\\)\|", line[1:-1])]
            cells[0] = cells[0].strip(chr(96))
            yield section, number, cells


def observations(rec, data):
    documents = {
        doc["path"].split("/")[1].split("_")[0]: doc["path"]
        for doc in rec["documents"] if doc["path"].startswith("reports/")
    }
    require(set(documents) == {f"{i:02}" for i in range(1, 101)}, "百篇审计编号不完整")
    pages = {doc["path"]: reader_path(rec, i, doc) for i, doc in enumerate(rec["documents"], 1)}
    groups, tasks, checks, cards = {}, {}, {}, {}
    for prefix, name in documents.items():
        for section, number, cells in tables(data, name):
            if section == "8" and (match := re.match(fr"V{prefix}-\d+", cells[0])):
                require(match[0] not in checks, f"重复验证编号 {match[0]}")
                checks[match[0]] = f"{pages[name]}#L{number}"
    for _, number, cells in tables(data, documents["96"]):
        if re.fullmatch(r"G\d{3}", cells[0]) and len(cells) == 5 and cells[1] in ("P0", "P1", "P2"):
            group, _, members, _, owner = cells
            for fid in members.split("、"):
                require(fid not in groups, f"重复主组 {fid}")
                groups[fid] = (group, number, members, owner)
    require(len(groups) == 739 and len({g[0] for g in groups.values()}) == 735, "主组映射缺失")

    # Chapter 100 assigns high-priority groups and a separate set of governance items.
    # A shared group does not give a lower-priority member an implied work order.
    for _, number, cells in tables(data, documents["100"]):
        key = cells[0]
        if re.fullmatch(r"W\d{3}", key) and len(cells) == 7 and re.fullmatch(r"S\d", cells[1]):
            require(key not in cards, f"重复工单 {key}")
            cards[key] = f"{pages[documents['100']]}#L{number}"
        elif re.fullmatch(r"G\d{3}", key) and len(cells) == 7 and cells[1] in ("P0", "P1"):
            for fid in cells[3].split("、"):
                require(groups[fid][0] == key and fid not in tasks, f"工单归属冲突 {fid}")
                tasks[fid] = (cells[2], number, cells[4])
        elif re.fullmatch(r"F\d{2}-\d+", key) and len(cells) == 5 and re.fullmatch(r"W\d{3}", cells[2]):
            require(key not in tasks and key not in groups, f"治理工单重复 {key}")
            tasks[key] = (cells[2], number, cells[3] + "。验 " + cells[4])
    require(len(cards) == 136 and len(tasks) == 451, "工单表数量变化")

    counts = Counter()
    for prefix, name in documents.items():
        for section, number, cells in tables(data, name):
            fid = cells[0]
            if section != "4" or not re.fullmatch(fr"F{prefix}-\d+", fid):
                continue
            require(len(cells) == 7, f"发现表列数异常 {fid}")
            _, priority, where, impact, cause, effort, risk = cells
            counts[priority] += 1
            links = {}
            details = {"原表定位": where, "根因": cause, "难度": effort, "红线": risk}
            if 1 <= int(prefix) <= 45 or 51 <= int(prefix) <= 95:
                require(fid in groups, f"缺少主组 {fid}")
                group, line, members, owner = groups.pop(fid)
                details.update({"主组": group, "主组依据": f"96 L{line} · {members} · {owner}"})
                links[group] = f"{pages[documents['96']]}#L{line}"
            else:
                details["类型"] = "治理发现"
            require((fid in tasks) == (priority in ("P0", "P1")), f"工单等级不一致 {fid}")
            if fid in tasks:
                card, ref, action = tasks.pop(fid)
                require(card in cards, f"缺少工单 {card}")
                details.update({"建议工单": card, "实施与待验": f"100 L{ref} · {action}"})
                links[card] = cards[card]
                for check in re.findall(r"V\d+-\d+", action):
                    require(check in checks, f"缺少验证编号 {check}")
                    links[check] = checks[check]
            yield dict(
                id=fid, document=name, line=number, title=impact, priority=priority,
                evidence="静态审计，待实测", details=details, reviewData={"auditLinks": links},
            )
    require(not groups and not tasks and len(checks) == 877, "审计映射未闭合")
    require(counts == {"P0": 1, "P1": 450, "P2": 328}, "优先级数量变化")
