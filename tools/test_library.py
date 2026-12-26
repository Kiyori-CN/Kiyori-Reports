"""Offline regression suite with synthetic batches. Never writes real histories or reports."""

from argparse import Namespace
from contextlib import contextmanager
from pathlib import Path
import io
import shutil
import tempfile
import unittest
import zipfile

from archive_store import (
    ROOT,
    add_batch,
    confined,
    input_files,
    json_bytes,
    location,
    read_catalog,
    read_json,
    relative,
    validate_payload,
)
from library import LEDGER, intake, materialize, plan, record
from findings import collect


@contextmanager
def sandbox():
    scratch = confined(ROOT, "work")
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sample-", dir=scratch) as td:
        base = Path(td)
        folder = base / "离线 资料"
        assert folder.resolve().is_relative_to(ROOT.resolve() / "work")
        (folder / "_tracking").mkdir(parents=True)
        (folder / LEDGER).write_bytes(json_bytes(dict(schema=1, events=[])))
        (folder / "README.md").write_text("# 测试使用说明\n", encoding="utf8")
        shutil.copytree(ROOT / "tools" / "ui", folder / "tools" / "ui")
        inputs = base / "input"
        shutil.copytree(ROOT / "_templates", inputs)
        yield folder, inputs


def args(uid, **kw):
    return Namespace(
        **dict(
            dict(
                uid=uid,
                previous="待复核",
                to="已确认",
                note="本地测试",
                task="",
                commit="",
                proof="",
                dry_run=False,
            ),
            **kw,
        )
    )


def structured(inputs):
    f = inputs / "intake.json"
    r = read_json(f)
    r.update(parser="simple-v1", expected=1)
    r["include"].append("findings.json")
    f.write_bytes(json_bytes(r))
    return f


class LibraryTests(unittest.TestCase):
    def test_real_archive_matches(self):
        items = read_catalog()
        events = read_json(ROOT / LEDGER)
        _, stats = plan(ROOT, items, events)
        self.assertTrue(stats["batches"] and stats["checkedLinks"] > 0)
        self.assertEqual(stats["issues"], sum(m["expected"] for m, _ in items.values()))

    def test_trial_empty_library_and_idempotent_rebuild(self):
        with sandbox() as (r, inputs):
            events = read_json(r / LEDGER)
            spec = inputs / "intake.json"
            before = {p.relative_to(inputs): p.read_bytes() for p in inputs.rglob("*") if p.is_file()}
            self.assertTrue(intake(r, {}, events, spec, inputs, True)["dryRun"])
            self.assertFalse((r / "_catalog").exists())
            self.assertFalse((r / "index.html").exists())
            stats = intake(r, {}, events, spec, inputs, False)
            self.assertEqual((stats["batches"], stats["issues"]), (1, 0))
            self.assertEqual(
                before, {p.relative_to(inputs): p.read_bytes() for p in inputs.rglob("*") if p.is_file()}
            )
            base = read_catalog(r)
            self.assertEqual(materialize(r, base, events, True)["written"], 0)
            self.assertEqual(materialize(r, base, events)["written"], 0)
            with self.assertRaisesRegex(ValueError, "存在"):
                intake(r, base, events, spec, inputs, False)

    def test_events_rollback_state_and_evidence(self):
        with sandbox() as (r, inputs):
            events = read_json(r / LEDGER)
            spec = structured(inputs)
            intake(r, {}, events, spec, inputs, False)
            lib = read_catalog(r)
            uid = next(iter(collect(lib, events)))
            path = r / LEDGER
            initial = path.read_bytes()
            record(r, lib, args(uid, dry_run=True), events, initial)
            self.assertEqual(path.read_bytes(), initial)
            with self.assertRaisesRegex(ValueError, "需要可复核依据"):
                record(r, lib, args(uid, to="已验证解决"), events, initial)
            with self.assertRaisesRegex(ValueError, "前置状态"):
                record(r, lib, args(uid, previous="已确认"), events, initial)
            self.assertEqual(path.read_bytes(), initial)
            record(r, lib, args(uid), events, initial)
            self.assertEqual(collect(lib, read_json(path))[uid]["status"], "已确认")
            with self.assertRaisesRegex(ValueError, "文件在生成中变化"):
                record(r, lib, args(uid), events, initial)
            record(
                r,
                lib,
                args(uid, previous="已确认", to="已验证解决", proof="仅合成验证"),
                read_json(path),
                path.read_bytes(),
            )
            record(r, lib, args(uid, previous="已验证解决", to="待复核"), read_json(path), path.read_bytes())
            current = collect(lib, read_json(path))[uid]
            self.assertEqual(current["status"], "待复核")
            self.assertEqual(len(current["changes"]), 3)
            self.assertEqual(materialize(r, lib, read_json(path), True)["written"], 0)

    def test_duplicate_local_id_across_batches(self):
        with sandbox() as (r, inputs):
            spec = structured(inputs)
            for key in ["20261218-example", "20261218-second"]:
                current, files = input_files(spec, inputs)
                current.update(id=key, folder=key)
                add_batch(r, current, files)
            rows = collect(read_catalog(r), read_json(r / LEDGER))
            self.assertEqual(len(rows), 2)
            self.assertEqual(len(set(row["id"] for row in rows.values())), 1)
            self.assertNotEqual(*rows.keys())

    def test_markdown_destinations_with_spaces_and_brackets(self):
        from markdown_it import MarkdownIt
        from urllib.parse import unquote

        with sandbox() as (r, inputs):
            spec = inputs / "intake.json"
            rec = read_json(spec)
            rec["folder"] = "导入 资料(旧)"
            rec["documents"][0]["title"] = "转义 ] 样本 [ 标题"
            spec.write_bytes(json_bytes(rec))
            intake(r, {}, read_json(r / LEDGER), spec, inputs, False)
            tokens = MarkdownIt().parse((r / "INDEX.md").read_text("utf8"))
            links = [
                unquote(t.attrGet("href"))
                for token in tokens
                for t in token.children or []
                if t.type == "link_open"
            ]
            self.assertIn(location(rec) + "/report.md", links)
            self.assertIn("read/" + rec["id"] + "-01.html", links)

    def test_stale_and_modified_output(self):
        with sandbox() as (r, inputs):
            events = read_json(r / LEDGER)
            intake(r, {}, events, inputs / "intake.json", inputs, False)
            f = r / "index.html"
            f.write_bytes(b"manual")
            with self.assertRaisesRegex(ValueError, "手改"):
                materialize(r, read_catalog(r), events)
            self.assertEqual(f.read_bytes(), b"manual")

    def test_original_landing_page_links_are_verified_during_dry_run(self):
        with sandbox() as (r, inputs):
            spec = inputs / "intake.json"
            rec = read_json(spec)
            rec["entry"] = "original.html"
            rec["include"].append("original.html")
            spec.write_bytes(json_bytes(rec))
            page = inputs / "original.html"
            page.write_text('<a href="missing.md">missing</a>', encoding="utf8")
            with self.assertRaisesRegex(ValueError, "文件不存在"):
                intake(r, {}, read_json(r / LEDGER), spec, inputs, True)
            page.write_text('<a href="#wrong">anchor</a>', encoding="utf8")
            with self.assertRaisesRegex(ValueError, "锚点不存在"):
                intake(r, {}, read_json(r / LEDGER), spec, inputs, True)
            page.write_text('<a id="ok" href="#ok">ok</a><a href="report.md">report</a>', encoding="utf8")
            self.assertTrue(intake(r, {}, read_json(r / LEDGER), spec, inputs, True)["dryRun"])
            self.assertFalse((r / "_catalog").exists())

    def test_inventory_detects_tampering(self):
        with sandbox() as (r, inputs):
            rec, files = input_files(inputs / "intake.json", inputs)
            saved = add_batch(r, rec, files)
            folder = r / location(saved)
            dest = folder / "report.md"
            dest.write_bytes(files["report.md"] + b"+")
            with self.assertRaisesRegex(ValueError, "原件变化"):
                read_catalog(r)
            dest.write_bytes(files["report.md"])
            (folder / "extra.txt").write_bytes(b"outside manifest")
            with self.assertRaisesRegex(ValueError, "清单与文件集不符"):
                read_catalog(r)

    def test_paths_and_zip_contents(self):
        for name in (
            "../file.txt",
            "/report.md",
            "D:/x.md",
            "link\\a",
            "aa//x",
            "NUL.txt",
            ".git/a",
            "x.md:stream",
            "x /y",
            "a/./b",
            "a/../b",
            "%2e/file",
            "PRN",
        ):
            with self.subTest(name=name), self.assertRaises(ValueError):
                relative(name)
        with sandbox() as (_, inputs):
            rec, files = input_files(inputs / "intake.json", inputs)
            rec["bundle"] = "source.zip"

            def content(name, data):
                b = io.BytesIO()
                with zipfile.ZipFile(b, "w") as z:
                    z.writestr(name, data)
                return b.getvalue()

            for path, data in (("../report.md", files["report.md"]), ("report.md", b"not original")):
                files["source.zip"] = content(path, data)
                with self.assertRaises(ValueError):
                    validate_payload(rec, files)
            files["source.zip"] = content("report.md", files["report.md"])
            validate_payload(rec, files)

    def test_wrong_heading_count_and_csv_formula(self):
        with sandbox() as (r, inputs):
            spec = structured(inputs)
            events = read_json(r / LEDGER)
            file = inputs / "findings.json"
            info = read_json(file)
            old = info[0]["line"]
            info[0]["line"] = 1
            file.write_bytes(json_bytes(info))
            with self.assertRaisesRegex(ValueError, "行号"):
                intake(r, {}, events, spec, inputs, False)
            self.assertFalse((r / "_catalog").exists())
            info[0].update(line=old, title=" =1+1")
            file.write_bytes(json_bytes(info * 2))
            with self.assertRaisesRegex(ValueError, "编号重复"):
                intake(r, {}, events, spec, inputs, False)
            file.write_bytes(json_bytes(info))
            text = (
                (inputs / "report.md")
                .read_text("utf8")
                .replace("### SAMPLE-01 · 用具体用户结果命名", "### SAMPLE-01 · =1+1")
            )
            (inputs / "report.md").write_text(text, encoding="utf8")
            intake(r, {}, events, spec, inputs, False)
            self.assertIn("' =1+1", (r / "_tracking/issues.csv").read_text("utf-8-sig"))

    def test_literal_tables_headings_and_source_boundaries(self):
        with sandbox() as (r, inputs):
            spec = inputs / "intake.json"
            report = read_json(spec)
            name = report["id"]
            doc = report["documents"][0]
            doc.update(format="plain", origin="excerpt")
            spec.write_bytes(json_bytes(report))
            events = read_json(r / LEDGER)
            with self.assertRaisesRegex(ValueError, "范围说明"):
                intake(r, {}, events, spec, inputs, True)
            doc.update(source="示例第 11–16 行")
            report["note"] = "原测试段落节选"
            spec.write_bytes(json_bytes(report))
            (inputs / "report.md").write_text(
                "自测报告\n一、核验\n工具\t结果\nA\t2 < 4\nB\t<iframe>\n", encoding="utf8"
            )
            stats = intake(r, {}, events, spec, inputs, False)
            self.assertEqual((stats["files"], stats["originals"], stats["excerpts"]), (1, 0, 1))
            body = (r / "read" / (name + "-01.html")).read_text("utf8")
            for term in ('<h2 id="L2">', '<tr id="L4">', "2 &lt; 4", "&lt;iframe&gt;", "下载节选"):
                self.assertIn(term, body)

    def test_offline_alignment_and_category_integrity(self):
        with sandbox() as (r, inputs):
            data = inputs / "report.md"
            data.write_text(
                "# 概述\n\n| 左 | 中 | 右 |\n| :--- | :---: | ---: |\n| 1 | 2 | 3 |\n", encoding="utf8"
            )
            intake(r, {}, read_json(r / LEDGER), inputs / "intake.json", inputs, False)
            body = next((r / "read").glob("2026*.html")).read_text("utf8")
            self.assertNotIn(" style=", body)
            for direction in ["left", "center", "right"]:
                self.assertEqual(body.count('class="align-' + direction + '"'), 2)
            parent = next(r.glob("07-*"))
            (parent / "orphan.md").write_bytes(b"orphan")
            with self.assertRaisesRegex(ValueError, "未登记"):
                read_catalog(r)

    def test_render_does_not_execute_archived_text(self):
        with sandbox() as (r, inputs):
            p = inputs / "report.md"
            p.write_text(
                "# 归档\n\n</script><script>alert(1)</script>\n\n![外链](https://example.invalid/no.png)\n",
                encoding="utf8",
            )
            intake(r, {}, read_json(r / LEDGER), inputs / "intake.json", inputs, False)
            body = next((r / "read").glob("2026*.html")).read_text("utf8")
            self.assertNotIn("<script>", body)
            self.assertNotIn("<img ", body)
            self.assertNotIn("<script>alert", (r / "index.html").read_text("utf8"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
