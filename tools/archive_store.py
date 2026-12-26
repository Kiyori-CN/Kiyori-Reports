"""Immutable originals and local-only catalogue. No Git, network or execution of bundled scripts."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tempfile
import zipfile
from datetime import date

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {
    "01": "综合审查",
    "02": "产品与功能设计",
    "03": "UI与交互设计",
    "04": "架构与代码质量",
    "05": "性能与包体优化",
    "06": "AI与Agent能力",
    "07": "专项问题调查",
    "08": "测试与验收",
    "09": "技术调研与竞品分析",
    "10": "重构与演进方案",
}
KINDS = ("审查报告", "技术调研", "验收记录", "设计方案", "交接材料")
STATUSES = (
    "待复核",
    "已确认",
    "已纳入计划",
    "修复中",
    "已修复待验证",
    "已验证解决",
    "暂缓",
    "不采纳",
    "已失效",
)
KEY = re.compile(r"\d{8}-[a-z][a-z0-9-]{1,39}")
ALLOWED = set(
    ".md .txt .html .csv .json .jsonl .py .cjs .zip .pdf .png .jpg .jpeg .webp .css .js .svg".split()
)
MACHINE = {
    "product-v1",
    "performance-20261211",
    "enterprise-20261211",
    "webtoapp-20261211",
    "full-audit-20261226",
    "simple-v1",
    "review-v1",
    "none",
    "numbered-tests",
    "ffmpeg-tests",
    "office-tests",
    "bili-tests",
    "toolchain-early",
}
RESERVED = re.compile(r"(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?", re.I)
META = {
    "id",
    "date",
    "category",
    "folder",
    "title",
    "summary",
    "tags",
    "kind",
    "source",
    "sourceHead",
    "baseline",
    "note",
    "documents",
    "entry",
    "bundle",
    "parser",
    "expected",
    "also",
    "links",
    "files",
    "schema",
}


def require(value, why):
    if not value:
        raise ValueError(why)


def safe_name(name):
    require(
        isinstance(name, str)
        and name
        and len(name) <= 175
        and not re.search(r'[\x00-\x1f<>:"/\\|?*#%]', name)
        and name == name.strip()
        and not name.endswith(".")
        and not name.startswith(".")
        and not RESERVED.fullmatch(name),
        f"不安全的文件名 {name!r}",
    )
    return name


def relative(path):
    require(isinstance(path, str) and 0 < len(path) < 215, f"路径长度无效 {path!r}")
    for part in path.split("/"):
        safe_name(part)
    return path


def unlinked(path):
    """Reject junctions, symlinks and other reparse points, including a dangling Windows link."""
    if not os.path.lexists(path):
        return
    info = path.lstat()
    require(
        not path.is_symlink()
        and not (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT),
        f"拒绝链接或重解析点 {path}",
    )


def confined(base, rel):
    base = Path(base).absolute()
    unlinked(base)
    p = base
    for part in relative(rel).split("/"):
        p /= part
        unlinked(p)
    require(p.resolve().is_relative_to(base.resolve()), f"超出根目录 {rel}")
    return p


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def read_json(p):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            require(k not in out, f"{p.name} JSON 键重复 {k}")
            out[k] = v
        return out

    return json.loads(p.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def digest(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def location(rec):
    return rec["category"] + "-" + CATEGORIES[rec["category"]] + "/" + rec["date"] + "_" + rec["folder"]


def validate_meta(rec):
    require(isinstance(rec, dict) and rec.get("schema") == 1, "资料描述需使用 schema 1")
    require(not set(rec) - META, f"未知元数据字段 {set(rec) - META}")
    for field in ("id", "date", "category", "folder", "title", "summary", "kind", "source", "parser"):
        require(
            isinstance(rec.get(field), str) and rec[field].strip() and "\n" not in rec[field],
            f"缺少有效字段 {field}",
        )
    key = rec["id"]
    require(
        KEY.fullmatch(key)
        and date.fromisoformat(rec["date"]).isoformat() == rec["date"]
        and key[:8] == rec["date"].replace("-", ""),
        f"编号与日期不一致 {key}",
    )
    require(rec["category"] in CATEGORIES and rec["kind"] in KINDS, f"分类或资料类型无效 {key}")
    require(rec["parser"] in MACHINE, f"未知提取规则 {key}")
    require(type(rec.get("expected")) is int and rec["expected"] >= 0, f"缺少预期条目数 {key}")
    require(
        isinstance(rec.get("tags"), list)
        and all(isinstance(tag, str) and tag.strip() for tag in rec["tags"]),
        f"标签必须是字符串数组 {key}",
    )
    for field in ("sourceHead", "baseline", "note"):
        require(isinstance(rec.get(field, ""), str), f"{key} {field} 需要字符串")
    for field in ("also", "links"):
        require(isinstance(rec.get(field, []), list), f"{key} {field} 需要数组")
    safe_name(rec["folder"])
    docs = rec["documents"]
    require(isinstance(docs, list) and docs, f"没有可读正文 {key}")
    seen = set()
    for doc in docs:
        require(
            isinstance(doc, dict)
            and set(doc) <= {"path", "title", "base", "source", "date", "format", "origin"},
            f"文档描述无效 {key}",
        )
        path = relative(doc["path"])
        require(
            path.lower().endswith((".md", ".txt", ".pdf", ".html")) and path not in seen,
            f"正文格式或名称重复 {path}",
        )
        require(isinstance(doc["title"], str) and doc["title"].strip(), f"缺少题名 {path}")
        if "date" in doc:
            require(date.fromisoformat(doc["date"]).isoformat() == doc["date"], f"正文日期无效 {path}")
        require(doc.get("format", "markdown") in ("markdown", "plain"), f"不支持的文稿标记 {path}")
        require(
            doc.get("origin", "copy") in ("copy", "restored", "excerpt", "generated"), f"取件类型无效 {path}"
        )
        if doc.get("origin") == "generated":
            require(rec["parser"] == "review-v1", "生成正文必须来自标准报告")
        if doc.get("origin", "copy") != "copy":
            require(doc.get("source") and rec.get("note"), f"恢复文稿需要来源与范围说明 {path}")
        seen.add(path)
    for name in ["entry", "bundle"]:
        if rec.get(name):
            relative(rec[name])
    if rec.get("bundle"):
        require(rec["bundle"].endswith(".zip"), "原包应为 ZIP")
    for other in rec.get("links", []):
        require(isinstance(other, str) and KEY.fullmatch(other) and other != key, f"关联编号无效 {key}")


def validate_payload(rec, payload):
    validate_meta(rec)
    require(len(payload) == len({n.casefold() for n in payload}), "文件在 Windows 上重名")
    for path, content in payload.items():
        relative(path)
        require(PurePosixPath(path).suffix.lower() in ALLOWED, f"不支持的原件格式 {path}")
        require(isinstance(content, bytes), f"文件内容无效 {path}")
    for doc in rec["documents"]:
        require(doc["path"] in payload, f"缺少正文 {doc['path']}")
    if rec.get("entry"):
        require(
            rec["entry"] in payload and rec["entry"].endswith((".html", ".pdf")),
            "阅读入口必须是随附的 HTML 或 PDF",
        )
    if "files" in rec:
        require(set(rec["files"]) == set(payload), f"{rec['id']} 清单与文件集不符")
        for name, data in payload.items():
            require(digest(data) == rec["files"][name], f"原件变化 {rec['id']}/{name}")
    if not rec.get("bundle"):
        return
    # Read each ZIP member only up to its expected length. Never extract files or run bundled tools.
    import io

    bundle = rec["bundle"]
    require(bundle in payload, "缺少原始交付压缩包")
    with zipfile.ZipFile(io.BytesIO(payload[bundle])) as z:
        names = set()
        for item in z.infolist():
            if item.is_dir():
                relative(item.filename.rstrip("/"))
                continue
            path = relative(item.filename)
            require(
                path not in names and path != bundle and path in payload, f"ZIP 条目重复或缺少对应原件 {path}"
            )
            require(item.file_size == len(payload[path]), f"ZIP 文件大小不匹配 {path}")
            require(z.read(item) == payload[path], f"ZIP 与原件不一致 {path}")
            names.add(path)
        require(names == set(payload) - {bundle}, f"原件与 ZIP 成员不对应 {rec['id']}")
    if "delivery-manifest.json" in payload:
        manifest = json.loads(payload["delivery-manifest.json"].decode("utf-8-sig"))
        for name, expected in manifest["files"].items():
            require(name in payload and digest(payload[name]) == expected, f"旧交付清单校验失败 {name}")


def inventory(directory):
    out = {}

    def visit(folder):
        unlinked(folder)
        for node in sorted(folder.iterdir()):
            unlinked(node)
            if node.is_dir():
                visit(node)
            else:
                require(node.is_file(), f"不是普通文件 {node}")
                name = relative(node.relative_to(directory).as_posix())
                out[name] = node.read_bytes()

    visit(directory)
    return out


def read_catalog(root=ROOT):
    library, seen = {}, set()
    registry = confined(root, "_catalog")
    if registry.exists():
        for spec in sorted(registry.glob("*.json"), reverse=True):
            unlinked(spec)
            rec = read_json(spec)
            validate_meta(rec)
            require(spec.stem == rec["id"] and "files" in rec, f"清单文件名或摘要缺失 {spec.name}")
            folder = location(rec)
            require(folder.casefold() not in seen, f"目录重复 {folder}")
            seen.add(folder.casefold())
            payload = inventory(confined(root, folder))
            validate_payload(rec, payload)
            library[rec["id"]] = (rec, payload)
    for key, (rec, _) in library.items():
        for related in rec.get("links", []):
            require(related in library, f"{key} 关联批次不存在 {related}")
    for code, category in CATEGORIES.items():
        parent = confined(root, f"{code}-{category}")
        if parent.exists():
            for node in parent.iterdir():
                unlinked(node)
                require(
                    node.is_dir() and node.relative_to(root).as_posix().casefold() in seen,
                    f"存在未登记的目录或文件，请先核对 {node}",
                )
    return library


def add_batch(root, data, files):
    """Caller has validated the projected library. Publish a whole new directory and a separate receipt."""
    rec = dict(data)
    require("files" not in rec, "登记描述不可预填原件摘要")
    files = dict(sorted(files.items()))
    rec["files"] = {path: digest(content) for path, content in files.items()}
    validate_payload(rec, files)
    target = confined(root, location(rec))
    marker = confined(root, "_catalog/" + rec["id"] + ".json")
    require(not marker.exists() and not target.exists(), f"同一编号或目录已存在，拒绝覆盖 {rec['id']}")
    target.parent.mkdir(exist_ok=True)
    marker.parent.mkdir(exist_ok=True)
    scratch = confined(root, "work")
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="intake-", dir=scratch) as tmp:
        stage = Path(tmp) / "batch"
        stage.mkdir()
        for rel, content in files.items():
            dest = confined(stage, rel)
            dest.parent.mkdir(exist_ok=True, parents=True)
            with dest.open("xb") as stream:
                stream.write(content)
        validate_payload(rec, inventory(stage))
        # The fixed Windows target provides non-overwriting rename. Keep sources intact on every path.
        staged_marker = Path(tmp) / "record.json"
        staged_marker.write_bytes(json_bytes(rec))
        require(not marker.exists() and not target.exists(), "入库时发现并发写入，请重新核对")
        stage.rename(target)
        try:
            staged_marker.rename(marker)
        except OSError:
            # Roll back only the directory we created if every byte is still ours.
            if not marker.exists() and inventory(target) == files:
                target.rename(stage)
            raise
    return rec


def input_files(spec, source):
    req = read_json(spec)
    require("files" not in req, "登记描述不可预填原件摘要")
    names = req.pop("include", None)
    require(
        isinstance(names, list) and names and len(set(names)) == len(names),
        "include 必须显式列出全部文件且不重复",
    )
    validate_meta(req)
    require(req["parser"] != "review-v1", "标准报告请通过待入库审核")
    files = {}
    for name in names:
        p = confined(source, name)
        require(p.is_file(), f"缺少源文件 {name}")
        files[name] = p.read_bytes()
    validate_payload(req, files)
    return req, files
