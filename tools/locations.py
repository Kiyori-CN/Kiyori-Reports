"""Source anchors using fixed, local Git roots. No checkout, lazy fetch, hooks or code execution."""

from __future__ import annotations
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import io
import os
import re
import shutil
import subprocess

from archive_store import confined, unlinked, require, read_json, json_bytes
from legacy_paths import ALIASES
from standard import source_path, Location, parse, token, parse_date

HEX = r"[0-9a-f]{40}(?:[0-9a-f]{24})?"
MAX_FILE = 6_000_000
MAX_LINES = 150_000
SNAPSHOT = "_tracking/source-snapshot.json"
RESULT = {
    "exact": "原位一致",
    "relocated": "唯一迁移",
    "modified": "内容有变",
    "ambiguous": "候选冲突",
    "missing": "路径缺失",
    "unverified": "待核对",
}
PATHS = {
    "K/": "apps/android/src/main/java/com/kiyori/",
    "C/": "apps/android/src/compatibility/java/com/ai/assistance/operit/",
}
RANGES = r"[0-9]+(?:[–－—~-][0-9]+)?(?:[、,，][ ]*[0-9]+(?:[–－—~-][0-9]+)?)*"
ENTERPRISE = re.compile(
    r"\]\(\.\./\.\./\.\./([A-Za-z0-9._/-]+)\)\s*(?:[第的]\s*|[：:])(" + RANGES + r")\s*行"
)

DIRECT_REF = re.compile(
    r"\x60([A-Za-z0-9_./-]+\.(?:kt|kts|java|ts|tsx|xml|py|rs|js|gradle|cpp)):(" + RANGES + r")\x60"
)
NAMED_REF = re.compile(
    r"(?<![A-Za-z0-9_/.])\x60?([A-Z][A-Za-z0-9_]+)(?:\.[a-zA-Z_]\w*)?\x60?\s*(?:第|的)\s*("
    + RANGES
    + r")\s*行"
)
PERF = re.compile(r"\b([KC]/[A-Za-z0-9._/-]+)\s*第\s*(" + RANGES + r")\s*行")
DECL = re.compile(
    r"^\s*(?:(?:public|internal|private|override|protected|static|suspend|open|inline|tailrec|actual|abstract|final|async|export|pub|data|sealed|const|enum|inner|external|operator|lateinit|default|nonisolated)\s+)*(fun|class|interface|object|def|function|fn|type|struct|val|var|const)\s+(?:<[^>]+>\s*)?(?:[\w.<>?]+\.)?([A-Za-z_][\w$]*)\b"
)
JAVA = re.compile(r"^\s*(?:public|private|protected|static)\s+(?:\w+[.<>?\[\]]*\s+)*([A-Za-z_$][\w$]*)\s*\(")


def legacy_references(rec, files, row):
    if "references" in row:
        return row["references"]
    found = []
    kind = rec["parser"]
    if kind == "full-audit-20261226":
        # Only explicit path:range citations from the source table, never prose or work orders.
        found = re.findall(r"(?<![\w./-])([\w./-]+\.[\w-]+):(" + RANGES + ")", row["details"]["原表定位"])
    elif kind == "product-v1":
        for s in row["locations"]:
            m = re.fullmatch(r"([A-Za-z0-9_./-]+):(" + RANGES + ")", s)
            if m:
                found.append((m[1], m[2]))
    elif kind in ("enterprise-20261211", "performance-20261211"):
        lines = files[row["document"]].decode("utf-8-sig").splitlines()[row["line"] :]
        end = next((i for i, line in enumerate(lines) if re.match(r"^#{1,3}\s", line)), len(lines))
        part = "\n".join(lines[:end])
        if kind == "enterprise-20261211":
            found = ENTERPRISE.findall(part)
        else:
            found = [(PATHS[p[:2]] + p[2:], s) for p, s in PERF.findall(part)]
        aliases = ALIASES.get(row["baseline"], {})
        for alias, ranges in DIRECT_REF.findall(part) + NAMED_REF.findall(part):
            if alias in aliases:
                found.append((aliases[alias], ranges))
    references = []
    seen = set()
    for path, description in found:
        try:
            source_path(path)
        except ValueError:
            continue
        for group in re.split(r"[、,，]", description):
            span = re.split(r"[–－—~-]", group)
            lo, hi = int(span[0]), int(span[-1])
            if not 1 <= lo <= hi or hi - lo >= 1500 or (path, lo, hi) in seen:
                continue
            seen.add((path, lo, hi))
            base = row["baseline"]
            item = dict(
                repository="Kiyori",
                path=path,
                startLine=lo,
                endLine=hi,
                role="related_logic",
                source="reported",
            )
            if re.fullmatch(HEX, base):
                item.update(commit=base, source="commit")
            references.append(item)
    return references


def refs_for(rec, files, row):
    refs = legacy_references(rec, files, row)
    result = []
    for entry in refs:
        item = dict(entry)
        if item["repository"] == "Kiyori" and not item.get("commit") and item["source"] == "commit":
            parent = row.get("baselineInfo", {}).get("commit")
            if parent:
                item["commit"] = parent
        result.append(item)
    return result


def normalized(text):
    return text.replace(b"\r\n", b"\n")


def hash_bytes(data):
    return sha256(data).hexdigest()


def strip_lines(raw):
    lines = normalized(raw).split(b"\n")
    if lines and not lines[-1]:
        lines.pop()
    return lines


def context_digest(lines, begin, end):
    return hash_bytes(b"\n".join(lines[max(0, begin - 3) : begin]) + b"\0" + b"\n".join(lines[end : end + 3]))


def nearby_symbol(lines, start):
    for index in range(start - 1, max(-1, start - 125), -1):
        line = lines[index][:400].decode("utf8", errors="replace")
        m = DECL.match(line)
        if m and (m[1] not in ("val", "var") or m[2].isupper() or index == start - 1):
            return m[2]
        java = JAVA.match(line)
        if java:
            return java[1]
    return None


def fingerprints(raw, lo, hi):
    text = normalized(raw)
    lines = strip_lines(text)
    require(
        b"\x00" not in text and 1 <= lo <= hi <= len(lines) and hi - lo < 1500, "文件为二进制或引用超出正文"
    )
    fragment = b"\n".join(lines[lo - 1 : hi])
    return {
        "fileSha256": hash_bytes(text),
        "snippetSha256": hash_bytes(fragment),
        "contextSha256": context_digest(lines, lo - 1, hi),
        "leadSha256": hash_bytes(lines[lo - 1]),
    }


def candidates(lines, lo, hi, marks, previous=None):
    """Linear scan with an inexpensive first-line filter. No source text leaves this process."""
    count = hi - lo + 1
    lead = marks.get("leadSha256")
    hits = []
    for offset in range(len(lines) - count + 1):
        if previous is not None:
            if not previous or lines[offset] != previous[0] or lines[offset : offset + count] != previous:
                continue
        else:
            if lead and hash_bytes(lines[offset]) != lead:
                continue
            if hash_bytes(b"\n".join(lines[offset : offset + count])) != marks["snippetSha256"]:
                continue
        hits.append(offset + 1)
        if len(hits) > 1500:
            break
    return hits


def match_text(current, lo, hi, marks, previous=None, *, renamed=False):
    lines = strip_lines(current)
    require(len(lines) <= MAX_LINES and b"\0" not in current, "文本过大或文件内容不适合定位")
    if not marks.get("snippetSha256") or not marks.get("fileSha256"):
        return dict(status="unverified", reason="未取得可验证的历史文本摘要")
    if not 1 <= lo <= hi or hi - lo >= 1500:
        return dict(status="unverified", reason="原始范围无效")
    same_file = hash_bytes(normalized(current)) == marks["fileSha256"]
    if same_file and (
        hi > len(lines) or hash_bytes(b"\n".join(lines[lo - 1 : hi])) != marks["snippetSha256"]
    ):
        return dict(status="unverified", reason="基线摘要与区间不一致")
    if previous is None and same_file:
        previous = lines[lo - 1 : hi]
    if previous is None and not marks.get("leadSha256") and len(current) * (hi - lo + 1) > 120_000_000:
        return dict(status="unverified", reason="缺少首行摘要，人工复核大文件定位")
    hits = candidates(lines, lo, hi, marks, previous)
    n = len(hits)
    point = None
    if same_file:
        point = lo
    elif n == 1:
        point = hits[0]
    elif n > 1 and n <= 1500 and marks.get("contextSha256"):
        match = [p for p in hits if context_digest(lines, p - 1, p + hi - lo) == marks["contextSha256"]]
        if len(match) == 1:
            point = match[0]
    if point is not None:
        return dict(
            status="exact" if point == lo and not renamed else "relocated",
            startLine=point,
            endLine=point + hi - lo,
            occurrences=n,
            fileUnchanged=same_file,
        )
    if hits:
        return dict(
            status="ambiguous", candidateLines=hits[:8], occurrences=n, reason="同一片段在文件内有多个候选"
        )
    return dict(status="modified", reason="已找不到相同的代码区间")


class GitSource:
    """Trusted repository selected by the local process, never by a submitted path."""

    def __init__(self, path):
        self.root = Path(path).absolute()
        require(self.root.is_dir(), "源码目录不可用")
        unlinked(self.root)
        self.git = shutil.which("git")
        require(self.git and Path(self.git).is_absolute(), "没有可用的 Git")
        top = Path(self.run("rev-parse", "--show-toplevel").decode("utf8").strip())
        require(self.root.resolve() == top.resolve(), "指定的源码目录并非仓库根")
        self.head = self.revision()
        self.trees = {}
        self.blobs = {}
        self.working = {}
        self.renames = {}

    def run(self, *args, stdin=None, timeout=35):
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        env.update(
            GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1"
        )
        cmd = [
            self.git,
            "--no-optional-locks",
            "--literal-pathspecs",
            "-c",
            "core.fsmonitor=false",
            "-c",
            "core.hooksPath=NUL",
            *args,
        ]
        try:
            proc = subprocess.run(
                cmd, cwd=self.root, input=stdin, capture_output=True, env=env, timeout=timeout, check=False
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise ValueError("Git 读取失败或超时") from exc
        require(proc.returncode == 0, "Git 对象或仓库不可用")
        return proc.stdout

    def revision(self):
        value = self.run("rev-parse", "--verify", "HEAD").decode().strip()
        require(re.fullmatch(HEX, value), "无法识别当前提交")
        return value

    def baseline(self):
        branch = self.run("rev-parse", "--abbrev-ref", "HEAD").decode("utf8").strip()
        dirty = bool(
            self.run("status", "--porcelain=v1", "--untracked-files=normal", "--ignore-submodules=none")
        )
        return dict(commit=self.head, branch=branch, worktree="dirty" if dirty else "clean")

    def tree(self, sha):
        require(re.fullmatch(HEX, sha or ""), "需要完整 Git 提交哈希")
        if sha not in self.trees:
            require(len(self.trees) < 20, "单轮引用基线过多，请缩小范围")
            listing = self.run("ls-tree", "-rz", "--full-tree", sha + "^{commit}")
            table = {}
            for entry in listing.split(b"\0"):
                if not entry:
                    continue
                info, name = entry.split(b"\t", 1)
                mode, kind, oid = info.split()
                if mode in (b"100644", b"100755") and kind == b"blob":
                    table[name.decode("utf-8", errors="replace")] = oid.decode()
            self.trees[sha] = table
        return self.trees[sha]

    def load(self, oids):
        source = sorted(set(oids) - self.blobs.keys())
        if not source:
            return
        require(all(re.fullmatch(HEX, key) for key in source), "无效 Git 对象")
        blob_input = ("\n".join(source) + "\n").encode("ascii")
        sizes = self.run("cat-file", "--batch-check", stdin=blob_input).decode("ascii").splitlines()
        usable = []
        for line, key in zip(sizes, source, strict=True):
            fields = line.split()
            if len(fields) == 3 and fields[1] == "blob" and int(fields[2]) <= MAX_FILE:
                usable.append((key, int(fields[2])))
            else:
                self.blobs[key] = None
        require(
            sum(len(v) for v in self.blobs.values() if v is not None) + sum(n for k, n in usable)
            <= 135_000_000,
            "本轮基线文件总量过大，请分批读取",
        )
        if not usable:
            return
        data = io.BytesIO(
            self.run("cat-file", "--batch", stdin=("\n".join(k for k, _ in usable) + "\n").encode("ascii"))
        )
        for key, n in usable:
            require(data.readline().decode().split() == [key, "blob", str(n)], "Git 返回的对象不一致")
            self.blobs[key] = data.read(n)
            require(data.read(1) == b"\n", "未能完整读取 Git 对象")

    def current(self, path):
        source_path(path)
        if path not in self.working:
            p = confined(self.root, path)
            if not p.exists():
                self.working[path] = None
            else:
                require(p.is_file() and p.stat().st_size <= MAX_FILE, "文件过大或不是普通文件")
                raw = p.read_bytes()
                require(len(raw) <= MAX_FILE and b"\0" not in raw, "文件过大或包含二进制内容")
                require(
                    sum(len(b) for b in self.working.values() if b is not None) + len(raw) <= 135_000_000,
                    "本轮工作区文件过多，请分批定位",
                )
                self.working[path] = raw
        return self.working[path]

    def moves(self, sha):
        if sha not in self.renames:
            require(re.fullmatch(HEX, sha or ""), "无效改名基线")
            raw = self.run(
                "diff",
                "--no-ext-diff",
                "--no-textconv",
                "--diff-filter=R",
                "--find-renames=65%",
                "--name-status",
                "-z",
                sha,
                self.head,
                "--",
            )
            vals = raw.decode("utf8", errors="replace").split("\0")
            self.renames[sha] = {
                vals[i + 1]: vals[i + 2] for i in range(0, len(vals) - 2, 3) if vals[i].startswith("R")
            }
        return self.renames[sha]

    def consistent(self):
        require(self.head == self.revision(), "定位期间 HEAD 已变化，请重试")
        for name, raw in self.working.items():
            p = confined(self.root, name)
            require(
                (
                    not p.exists()
                    if raw is None
                    else (p.is_file() and p.stat().st_size == len(raw) and p.read_bytes() == raw)
                ),
                "定位期间文件发生变化，请重新采集",
            )


HASH_KEYS = ("fileSha256", "snippetSha256", "leadSha256", "contextSha256")


def unable(reason, status="unverified"):
    return {"status": status, "reason": reason}


class Resolver:
    def __init__(self, repo):
        self.stores = {"Kiyori": GitSource(repo)}
        self.oid_map = {}
        self.errors = {}

    def store(self, key):
        require(key in ("Kiyori", "libraries/terminal"), "未知仓库")
        if key not in self.stores:
            self.stores[key] = GitSource(confined(self.stores["Kiyori"].root, key))
        return self.stores[key]

    def capture(self, value):
        ref = parse(Location, {**value, "source": "reported"})
        src = self.store(ref.repository)
        require(ref.path in src.tree(src.head), "只允许采集当前提交已跟踪的文件")
        raw = src.current(ref.path)
        require(raw is not None, "无法读取当前文件")
        marks = fingerprints(raw, ref.startLine, ref.endLine)
        obj = ref.model_dump(exclude_none=True)
        obj.update(marks, source="workspace", commit=src.head)
        return obj

    def preload(self, items):
        groups = defaultdict(set)
        for ref in items:
            if ref["source"] == "commit":
                groups[ref["repository"], ref.get("commit")].add(ref["path"])
        for (repo, sha), paths in groups.items():
            try:
                store = self.store(repo)
                tree = store.tree(sha)
                keys = []
                for p in paths:
                    if p in tree:
                        keys.append(tree[p])
                        self.oid_map[repo, sha, p] = tree[p]
                store.load(keys)
            except (ValueError, OSError):
                self.errors[repo, sha] = "本机无法读取指定基线，未联网补取"

    def resolve_one(self, item):
        ref = parse(Location, item)
        src = self.store(ref.repository)
        path = ref.path
        sha = ref.commit
        marks = {k: item[k] for k in HASH_KEYS if item.get(k)}
        if ref.source == "reported":
            return unable("作者提供的位置缺少可还原的内容基线")
        lo, hi = ref.startLine, ref.endLine
        previous = None
        if ref.source == "commit":
            if (ref.repository, sha) in self.errors:
                return unable(self.errors[ref.repository, sha])
            oid = self.oid_map.get((ref.repository, sha, path))
            old = src.blobs.get(oid)
            if old is None:
                return unable("历史提交没有对应的普通文本文件，或对象不可用")
            try:
                actual = fingerprints(old, lo, hi)
            except ValueError:
                return unable("历史版本中的范围无效或文件不是文本")
            if any(marks[k] != actual[k] for k in marks):
                return unable("报告摘要与历史版本不匹配")
            marks = actual
            previous = strip_lines(old)[lo - 1 : hi]
        tree = src.tree(src.head)
        current_path = path
        if path not in tree:
            if sha and sha != src.head:
                current_path = src.moves(sha).get(path)
                if not current_path and ref.source == "commit":
                    matches = [p for p, o in tree.items() if o == oid]
                    if len(matches) > 1:
                        return unable("同一历史文件对应多个路径", "ambiguous")
                    if len(matches) == 1:
                        current_path = matches[0]
            if not current_path or current_path not in tree:
                return unable("当前提交找不到该路径或唯一改名记录", "missing")
        current = src.current(current_path)
        if current is None:
            return unable("本地工作区中缺少目标文件", "missing")
        result = match_text(current, lo, hi, marks, previous, renamed=current_path != path)
        result["currentPath"] = current_path
        result["baselineHashes"] = marks
        result["currentFileSha256"] = hash_bytes(normalized(current))
        if "startLine" in result:
            a = nearby_symbol(strip_lines(current), result["startLine"])
            if a:
                result.update(nearbySymbol=a, symbolSource="nearby")
        return result

    def run(self, refs):
        self.preload(refs)
        values = []
        for item in refs:
            try:
                values.append(self.resolve_one(item))
            except (ValueError, OSError):
                values.append(unable("当前仓库、文本或路径不满足安全定位条件"))
        return values

    def finish(self):
        for source in self.stores.values():
            source.consistent()


def all_refs(lib, rows):
    return {k: refs_for(*lib[row["batch"]], row) for k, row in rows.items()}


def snapshot_of(repo, index):
    from curation import timestamp

    resolver = Resolver(repo)
    base = resolver.store("Kiyori").baseline()
    items = [item for refs in index.values() for item in refs]
    results = iter(resolver.run(items))
    entries = {}
    for uid, refs in index.items():
        if refs:
            entries[uid] = dict(fingerprint=token(refs), locations=[next(results) for ref in refs])
    bases = {"Kiyori": base}
    for name, src in resolver.stores.items():
        if name != "Kiyori":
            bases[name] = src.baseline()
    resolver.finish()
    return dict(schema=1, observedAt=timestamp(), repositories=bases, rows=entries)


def read_snapshot(root, rows, proposed=None):
    path = confined(root, SNAPSHOT)
    data = proposed if proposed is not None else read_json(path) if path.is_file() else None
    if data is None:
        return dict(schema=1, observedAt=None, repositories={}, rows={})
    require(
        type(data) == dict
        and set(data) == {"schema", "observedAt", "repositories", "rows"}
        and data["schema"] == 1,
        "定位快照结构有误",
    )
    parse_date(data["observedAt"])
    require(isinstance(data["repositories"], dict) and "Kiyori" in data["repositories"], "快照缺少项目基线")
    from standard import Baseline

    for name, base in data["repositories"].items():
        require(
            name in ("Kiyori", "libraries/terminal") and parse(Baseline, base).commit, "定位仓库或提交无效"
        )
    require(type(data["rows"]) == dict and set(data["rows"]) <= set(rows), "定位快照引用了缺失记录")
    for uid, d in data["rows"].items():
        require(
            type(d) == dict
            and set(d) == {"fingerprint", "locations"}
            and re.fullmatch(r"[0-9a-f]{64}", d["fingerprint"])
            and type(d["locations"]) == list,
            "定位记录结构错误",
        )
        for loc in d["locations"]:
            require(
                type(loc) == dict
                and loc.get("status") in RESULT
                and set(loc)
                <= {
                    "status",
                    "reason",
                    "currentPath",
                    "nearbySymbol",
                    "symbolSource",
                    "startLine",
                    "endLine",
                    "candidateLines",
                    "baselineHashes",
                    "currentFileSha256",
                    "fileUnchanged",
                    "occurrences",
                },
                "定位结果结构错误",
            )
            if "currentPath" in loc:
                source_path(loc["currentPath"])
            if loc["status"] in ("exact", "relocated"):
                require(
                    "currentPath" in loc
                    and type(loc.get("startLine")) == type(loc.get("endLine")) == int
                    and 1 <= loc["startLine"] <= loc["endLine"]
                    and "baselineHashes" in loc
                    and "currentFileSha256" in loc,
                    "已匹配的定位缺少范围或内容摘要",
                )
            for value in [*loc.get("baselineHashes", {}).values(), loc.get("currentFileSha256", "0" * 64)]:
                require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value), "非法定位摘要")
    return data


def condensed(ref, location):
    data = dict(
        path=ref["path"], lo=ref["startLine"], hi=ref["endLine"], role=ref["role"], status=location["status"]
    )
    if ref["repository"] != "Kiyori":
        data["repository"] = ref["repository"]
    if ref.get("symbol"):
        data["symbol"] = ref["symbol"]
    if "nearbySymbol" in location:
        data["nearby"] = location["nearbySymbol"]
    path = location.get("currentPath", ref["path"])
    if path != ref["path"]:
        data["nowPath"] = path
    if "startLine" in location:
        data.update(start=location["startLine"], end=location["endLine"])
    for key in ["candidateLines", "occurrences", "reason"]:
        if key in location and (key != "occurrences" or location[key] > 1):
            data[key] = location[key]
    return data


def attach(root, lib, rows, snapshot=None):
    data = read_snapshot(root, rows, snapshot)
    counts = Counter()
    refs = all_refs(lib, rows)
    for uid, row in rows.items():
        entry = data["rows"].get(uid)
        original = refs[uid]
        fresh = entry and token(original) == entry["fingerprint"]
        results = entry["locations"] if fresh else [unable("位置需重新采集")] * len(original)
        require(len(results) == len(original), "快照和原始位置数量不符")
        row["code"] = [condensed(ref, loc) for ref, loc in zip(original, results)]
        counts.update(l["status"] for l in results)
    return dict(
        observedAt=data["observedAt"],
        repositories=data["repositories"],
        counts=dict(sorted(counts.items())),
        references=sum(counts.values()),
        issues=sum(bool(ref) for ref in refs.values()),
    )


def refresh(root, lib, events, repo, *, dry_run=False):
    import library
    from findings import collect

    path = confined(root, SNAPSHOT)
    before = path.read_bytes() if path.is_file() else None
    rows = collect(lib, events)
    sample = snapshot_of(repo, all_refs(lib, rows))
    updates, stats = library.plan(root, lib, events, snapshot=sample)
    if not dry_run:
        library.write_bytes(root, SNAPSHOT, json_bytes(sample), before)
        library.apply_updates(root, updates)
    return dict(dryRun=dry_run, source=stats["source"], changed=len(updates))
