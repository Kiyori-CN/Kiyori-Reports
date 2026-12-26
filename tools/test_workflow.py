"""Regression tests for the multi-client workflow. All mutations use temporary copies."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
import hashlib
import io
import json
import subprocess
import sys
import unittest

from archive_store import ROOT, read_json, json_bytes, read_catalog, confined, digest
import curation, forms, handoff, library, locations, mcp_server, review, standard
from test_library import sandbox
from service import Service

ACTOR = dict(client="独立检查", access="local")
EVIDENCE = dict(method="unit", observation="合成输入，调用返回已核对")
KEY = "20261216-fixture"
UID = KEY + "/REC-01"


def fixture(pair=False):
    obj = forms.template("code-review")
    obj.update(
        batch=KEY,
        title="合成报告 · 验证",
        createdAt="2026-12-16T12:00:00+08:00",
        agent=ACTOR,
        limits=["仅模拟数据"],
        order=["REC-01"],
        summary="检查归档边界和链接",
    )
    obj.pop("example")
    first = obj["findings"][0]
    first.update(id="REC-01", title="并发审查后更新了不对应的状态", evidence=[EVIDENCE])
    first["locations"][0].update(path="test/data/Kotlin.kt", symbol="Example.apply")
    if pair:
        other = deepcopy(first)
        other.update(id="REC-02", title="并发审查后状态更新顺序错误")
        obj["findings"].append(other)
    return obj


def baseline(root):
    return {
        p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).digest()
        for p in root.rglob("*")
        if p.is_file()
    }


def admit(root, pair=False):
    admin = Service(root, mode="maintain")
    receipt = admin.call("reports.submit", {"report": fixture(pair)})
    admin.call("reports.import", dict(batch=KEY, digest=receipt["digest"]))
    return admin


def row(s, uid=UID):
    return s.call("issues.get", dict(uid=uid))["record"]


def ready(s):
    values = [
        dict(
            id=0,
            method="initialize",
            params={
                "protocolVersion": "2025-11-25",
                "capabilities": {},
                "clientInfo": {"name": "test", "version": "1"},
            },
        ),
        dict(method="notifications/initialized"),
    ]
    for v in values:
        s.handle(dict(v, jsonrpc="2.0"))


class StandardTests(unittest.TestCase):
    def test_templates_schema_and_empty_report(self):
        self.assertEqual(set(standard.PROFILES), set(forms.EXAMPLES))
        for name in standard.PROFILES:
            data = forms.template(name)
            self.assertTrue(standard.parse_report(data, example=True).example)
            with self.assertRaises(ValueError):
                standard.parse_report(data)
            data.pop("example")
            with self.assertRaises(ValueError):
                standard.parse_report(data)
        for path, raw in forms.schemas():
            schema = json.loads(raw)
            self.assertFalse(schema["additionalProperties"])
            self.assertTrue(schema["$schema"].endswith("2020-12/schema"))
        empty = {**fixture(), "findings": [], "order": []}
        self.assertFalse(standard.parse_report(empty).findings)
        empty["sections"] = []
        with self.assertRaises(ValueError):
            standard.parse_report(empty)

    def test_structure_dates_ranges_and_confidence(self):
        for values in (
            dict(createdAt="2026-12-15T05:00:00Z"),
            dict(createdAt="2026-12-16"),
            dict(project="Else"),
            dict(order=["unknown"]),
            dict(unknown=42),
            dict(related=[KEY]),
        ):
            with self.assertRaises(ValueError):
                standard.parse_report({**fixture(), **values})
        self.assertTrue(standard.parse_report({**fixture(), "createdAt": "2026-12-15T16:00:00Z"}))
        for changes in (
            dict(locations=[]),
            dict(priority="P9"),
            dict(confidence="confirmed", evidence=[dict(method="inference", observation="猜测")]),
            dict(pending=[]),
            dict(acceptance=[]),
            dict(evidence=[dict(method="benchmark", observation="无样本")]),
            dict(relations=[dict(target=UID, type="duplicate", reason="同一条")]),
        ):
            data = fixture()
            data["findings"][0].update(changes)
            with self.assertRaises(ValueError):
                standard.parse_report(data)
        for changes in (
            dict(startLine=100),
            dict(startLine=True),
            dict(source="commit"),
            dict(source="workspace"),
            dict(snippetSha256="1" * 64),
            dict(endLine=99999),
        ):
            data = fixture()
            data["findings"][0]["locations"][0].update(changes)
            with self.assertRaises(ValueError):
                standard.parse_report(data)

    def test_reject_ambiguous_json_private_or_active_text(self):
        for value in (b'{"a":1,"a":2}', b'{"x":NaN}', b'{"x":Infinity}', b'"\xff"', b"{}" * 1_000_001):
            with self.assertRaises(ValueError):
                standard.decode(value)
        for text in [
            "\u202e",
            "<script>x</script>",
            "Password=" + "q" * 30,
            "-----BEGIN PRIVATE KEY-----",
            "D:/other/notes",
            "\\\\host\\share\\notes",
            "/home/test/secret",
            "x\0x",
            "<iframe src='a'>",
        ]:
            with self.assertRaises(ValueError):
                standard.parse_report({**fixture(), "summary": text})
        for path in (
            "../x.kt",
            "d:/x.kt",
            "a\\x.kt",
            "work/a.kt",
            "a/local.properties",
            "a/.git/HEAD",
            "CON.kt",
            "a/x.exe",
            "a/secret.json",
        ):
            with self.assertRaises(ValueError):
                standard.source_path(path)

    def test_same_titles_no_auto_relationships(self):
        from indexing import similarity, feature

        a = feature("测试 #1", "Q", [])
        self.assertEqual(similarity(a, a)["score"], 100)
        one = [dict(path="shared.kt", nearby="main")]
        self.assertIsNone(similarity(feature("甲甲甲", "Q", one), feature("乙乙乙", "Q", one)))

    def test_unicode_plaintext_round_trip(self):
        with sandbox() as (root, _):
            data = fixture()
            data["summary"] = "[不应生成链接](https://example.invalid)"
            data["findings"][0].update(
                title="**标题** | 中文 [#] A&B", actual="a\n### 非标题\n![图片](https://example.invalid)"
            )
            svc = Service(root, mode="maintain")
            posted = svc.call("reports.submit", {"report": data})
            svc.call("reports.import", dict(batch=KEY, digest=posted["digest"]))
            self.assertEqual(row(svc)["details"]["当前行为"], data["findings"][0]["actual"])
            text = (root / "read" / (KEY + "-01.html")).read_text(encoding="utf8")
            self.assertNotIn('src="https://example.invalid"', text)
            self.assertNotIn('href="https://example.invalid"', text)


class QueueTests(unittest.TestCase):
    def test_preflight_submit_collision_and_rejection(self):
        with sandbox() as (root, _):
            before = baseline(root)
            reader = Service(root)
            submitter = Service(root, mode="submit")
            admin = Service(root, mode="maintain")
            body = dict(report=fixture())
            self.assertTrue(reader.call("reports.validate", body)["valid"])
            with self.assertRaises(ValueError):
                reader.call("reports.submit", body)
            self.assertEqual(before, baseline(root))
            posted = submitter.call("reports.submit", body)
            self.assertEqual(set(baseline(root)) - set(before), {"_inbox/" + KEY + ".json"})
            self.assertEqual(posted["status"], "pending")
            self.assertTrue(submitter.call("reports.submit", body)["existing"])
            with self.assertRaises(ValueError):
                submitter.call("reports.import", {})
            body["report"]["title"] = "发生变化"
            with self.assertRaisesRegex(ValueError, "拒绝覆盖"):
                submitter.call("reports.submit", body)
            with self.assertRaisesRegex(ValueError, "摘要"):
                admin.call("reports.import", dict(batch=KEY, digest="0" * 64))
            action = dict(batch=KEY, digest=posted["digest"], reason="请补充版本")
            admin.call("reports.reject", action)
            self.assertEqual([], admin.call("reports.inbox", {})["items"])
            self.assertEqual("rejected", admin.call("reports.pending", dict(batch=KEY))["status"])
            self.assertEqual(curation.inspect_store(root, {})["queue"], dict(rejected=1))
            with self.assertRaises(ValueError):
                admin.call("reports.import", dict(batch=KEY, digest=posted["digest"]))

    def test_tampered_inbox_and_duplicate_identifier(self):
        with sandbox() as (root, _):
            s = Service(root, mode="maintain")
            data = fixture(True)
            data["findings"][1]["id"] = "rec-01"
            with self.assertRaises(ValueError):
                s.call("reports.submit", {"report": data})
            receipt = s.call("reports.submit", {"report": fixture()})
            p = curation.pending(root, KEY)
            obj = read_json(p)
            obj["report"]["summary"] = "意外变更"
            p.write_bytes(json_bytes(obj))
            with self.assertRaisesRegex(ValueError, "摘要"):
                s.call("reports.import", dict(batch=KEY, digest=receipt["digest"]))
            self.assertFalse((root / "_catalog").exists())

    def test_recovery_after_registration_and_check(self):
        with sandbox() as (root, _):
            s = Service(root, mode="maintain")
            req = dict(report=fixture())
            receipt = s.call("reports.submit", req)
            request = dict(batch=KEY, digest=receipt["digest"])
            before = baseline(root)
            self.assertTrue(s.call("reports.import", dict(request, dryRun=True))["dryRun"])
            self.assertEqual(before, baseline(root))
            with patch.object(library, "apply_updates", side_effect=OSError("simulated")):
                with self.assertRaises(OSError):
                    s.call("reports.import", request)
            self.assertFalse((root / "work/library.lock").exists())
            self.assertFalse((root / "index.html").exists())
            self.assertGreater(s.call("reports.import", request)["recovered"], 0)
            self.assertEqual(row(s)["uid"], UID)
            self.assertEqual(s.call("reports.import", request)["recovered"], 0)
            self.assertEqual(
                library.materialize(root, read_catalog(root), read_json(root / library.LEDGER), check=True)[
                    "written"
                ],
                0,
            )

    def test_lock_and_source_digest(self):
        with sandbox() as (root, _):
            s = admit(root)
            self.assertIn("record", s.call("issues.get", dict(uid=UID)))
            with library.locked(root):
                with self.assertRaises(ValueError):
                    s.call("issues.get", dict(uid=UID))
                with self.assertRaises(ValueError):
                    s.call("reports.submit", dict(report=fixture()))
            saved = row(s)
            path = confined(root, saved["original"])
            path.write_bytes(path.read_bytes() + b" changed")
            with self.assertRaises(ValueError):
                s.call("issues.get", dict(uid=UID))


class ReviewTests(unittest.TestCase):
    def test_reviews_and_state_are_independent(self):
        with sandbox() as (root, _):
            s = admit(root)
            before = row(s)
            rev = before["revision"]
            payload = dict(
                uid=UID,
                reviewer=ACTOR,
                evidence=EVIDENCE,
                verdict="disputes",
                baseline=dict(worktree="dirty"),
                note="边界条件不同",
            )
            req = dict(revision=rev, data=payload)
            result = s.call("issues.add_review", req)
            self.assertEqual(len(row(s)["reviews"]), 1)
            self.assertEqual(row(s)["status"], "待复核")
            with self.assertRaisesRegex(ValueError, "版本"):
                s.call("issues.add_review", req)
            state = dict(
                uid=UID, revision=row(s)["revision"], previous="待复核", to="已验证解决", note="通过校验"
            )
            with self.assertRaisesRegex(ValueError, "依据"):
                s.call("issues.update_status", state)
            state["proof"] = "独立环境、合成回归样例已通过"
            s.call("issues.update_status", state)
            self.assertEqual(row(s)["status"], "已验证解决")
            with self.assertRaises(ValueError):
                s.call("issues.update_status", state)
            s.call(
                "issues.withdraw",
                dict(
                    revision=row(s)["revision"],
                    data=dict(uid=UID, eventId=result["eventId"], reason="参考版本不同", reviewer=ACTOR),
                ),
            )
            after = row(s)
            self.assertEqual(after["reviews"], [])
            self.assertTrue(after["auditLog"][0]["withdrawn"])
            self.assertEqual(after["status"], "已验证解决")
            p = root / curation.LOG
            data = read_json(p)
            data["entries"][0]["data"]["note"] = "篡改"
            p.write_bytes(json_bytes(data))
            with self.assertRaisesRegex(ValueError, "摘要"):
                library.plan(root, read_catalog(root), read_json(root / library.LEDGER))
            with self.assertRaises(ValueError):
                row(s)

    def test_links_inverse_conflicts_and_withdrawal(self):
        with sandbox() as (root, _):
            s = admit(root, True)
            other = KEY + "/REC-02"
            entry = dict(uid=UID, reviewer=ACTOR, type="conflicts", target=other, reason="适用条件不同")
            a, b = row(s), row(s, other)
            self.assertTrue(a["suggested"])
            response = s.call("issues.relate", dict(revision=a["revision"], data=entry))
            a2, b2 = row(s), row(s, other)
            self.assertEqual(a2["relations"][0]["other"], other)
            self.assertEqual(b2["relations"][0]["other"], UID)
            self.assertNotEqual(b2["revision"], b["revision"])
            self.assertFalse(a2["suggested"])
            for target in (UID, KEY + "/MISSING", other):
                with self.assertRaises(ValueError):
                    s.call("issues.relate", dict(revision=a2["revision"], data=dict(entry, target=target)))
            s.call(
                "issues.withdraw",
                dict(
                    revision=a2["revision"],
                    data=dict(uid=UID, eventId=response["eventId"], reviewer=ACTOR, reason="重新检查"),
                ),
            )
            self.assertFalse(row(s, other)["relations"])

    def test_attachment_gate_and_integrity(self):
        with sandbox() as (root, inputs):
            s = admit(root)
            evidence = dict(uid=UID, reviewer=ACTOR, evidence=EVIDENCE, caption="验收摘录", role="after")
            req = dict(revision=row(s)["revision"], data=evidence)
            with self.assertRaises(ValueError):
                s.call("issues.attach_evidence", dict(req, data=dict(evidence, file="outside.txt")))
            proof = inputs / "proof.txt"
            proof.write_bytes(("password=" + "x" * 32).encode())
            with self.assertRaises(ValueError):
                s.call("issues.attach_evidence", req, attachment=proof)
            proof.write_bytes(b"one test passed\n")
            s.call("issues.attach_evidence", req, attachment=proof)
            recorded = row(s)["evidenceFiles"][0]
            target = confined(root, recorded["file"])
            self.assertEqual(target.read_bytes(), proof.read_bytes())
            pack = handoff.export(s.catalog(), [UID])
            self.assertFalse((root / pack["directory"] / "_evidence").exists())
            second = handoff.export(s.catalog(), [UID], include_files=True)
            self.assertTrue((root / second["directory"] / recorded["file"]).is_file())
            self.assertEqual(curation.inspect_store(root, read_catalog(root))["attachments"], 1)
            target.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "摘要"):
                library.plan(root, read_catalog(root), read_json(root / library.LEDGER))

    def test_prevent_unspecified_binary_data(self):
        with sandbox() as (root, inputs):
            for name, raw in [
                ("f.png", b"not_png"),
                ("demo.js", b"alert(1)"),
                ("fake.webp", b"RIFFxxxxWEBPEXIF"),
            ]:
                p = inputs / name
                p.write_bytes(raw)
                with self.assertRaises(ValueError):
                    curation.checked_attachment(p)

    def test_report_line_bounds_and_filters(self):
        with sandbox() as (root, _):
            s = admit(root, True)
            result = s.call("issues.search", dict(file="DATA\\KOTLIN", symbol="apply", agent="独立", limit=1))
            self.assertEqual((result["total"], result["nextOffset"]), (2, 1))
            self.assertFalse(s.call("issues.search", dict(priority="P0"))["items"])
            self.assertEqual(s.call("reports.search", dict(q="归档边界"))["total"], 1)
            self.assertEqual(s.call("reports.get", dict(batch=KEY, document="report.md", lines=2))["end"], 2)
            with self.assertRaises(ValueError):
                s.call("reports.get", dict(batch=KEY, document="../../outside.txt"))
            with self.assertRaises(ValueError):
                s.call("issues.resolve_location", dict(uid=UID, live=True))
            self.assertEqual(
                s.call("issues.resolve_location", dict(uid=UID))["locations"][0]["checked"]["status"],
                "unverified",
            )
            self.assertNotIn("REC-02", s.catalog().excerpt(row(s)))
            brief = handoff.export(s.catalog(), [UID, KEY + "/REC-02"])
            base = root / brief["directory"]
            record = read_json(base / "manifest.json")
            for name, expected in record["files"].items():
                self.assertEqual(digest(confined(base, name).read_bytes()), expected)


class LocationTests(unittest.TestCase):
    def test_exact_lf_relocation_change_ambiguity_and_invalid_hash(self):
        old = b"one\r\ntwo\r\nthree\r\n"
        marks = locations.fingerprints(old, 2, 2)
        match = lambda v: locations.match_text(v, 2, 2, marks)
        self.assertEqual(match(b"one\ntwo\nthree\n")["status"], "exact")
        self.assertEqual(match(b"new\none\ntwo\nthree\n")["startLine"], 3)
        self.assertEqual(match(b"one\nother\nthree\n")["status"], "modified")
        out = match(b"one\ntwo\nother\ntwo\nthree\n")
        self.assertEqual((out["status"], out["candidateLines"]), ("ambiguous", [2, 4]))
        self.assertEqual(
            locations.match_text(old, 2, 2, dict(marks, snippetSha256="0" * 64))["status"], "unverified"
        )
        self.assertEqual(locations.match_text(old, 2, 2, marks, renamed=True)["status"], "relocated")

    def test_context_differentiates_a_single_copy(self):
        marks = locations.fingerprints(b"a\nb\nc\nbody\ne\nf\ng\n", 4, 4)
        now = b"body\nx\na\nb\nc\nbody\ne\nf\ng\n"
        result = locations.match_text(now, 4, 4, marks)
        self.assertEqual((result["occurrences"], result["startLine"]), (2, 6))
        with self.assertRaises(ValueError):
            locations.fingerprints(now, 8, 10)
        self.assertEqual(locations.nearby_symbol([b"internal fun demo() {", b"  body"], 2), "demo")

    def test_real_snapshot_and_short_id_collision(self):
        s = Service()
        for uid in ("F10", "N1"):
            with self.assertRaisesRegex(ValueError, "候选"):
                row(s, uid)
        current = row(s, "20261218-full/GROUP-07")
        self.assertEqual(current["title"], row(s, "GROUP-07")["title"])
        result = s.call("issues.resolve_location", dict(uid=current["uid"]))
        self.assertEqual(len(result["locations"]), len(current["code"]))
        self.assertIn("FunctionalPrompts.kt", result["locations"][0]["reported"]["path"])
        self.assertTrue(s.call("issues.search", dict(file="FunctionalPrompts.kt"))["total"])

    def test_dirty_history_is_not_relabelled_as_clean(self):
        data = {"parser": "enterprise-20261211"}
        files = {"index.md": "### F01\n[Example](../../../x.kt) 第 10–12、23 行\n".encode()}
        row_ = {"document": "index.md", "line": 1, "baseline": "a" * 40 + " + 当时未提交的改动"}
        refs = locations.legacy_references(data, files, row_)
        self.assertEqual([x["source"] for x in refs], ["reported", "reported"])
        self.assertNotIn("commit", refs[0])


class ProtocolTests(unittest.TestCase):
    def test_handshake_and_read_only_boundary(self):
        s = mcp_server.Protocol(Service())

        def send(method, **p):
            return s.handle(dict(jsonrpc="2.0", id=7, method=method, params=p))

        self.assertEqual(send("tools/list")["error"]["code"], -32002)
        ready(s)
        names = {t["name"] for t in send("tools/list")["result"]["tools"]}
        self.assertNotIn("reports.submit", names)
        self.assertNotIn("issues.update_status", names)
        self.assertNotIn("reports.capture_location", names)
        self.assertEqual(send("tools/call", name="reports.submit", arguments={})["error"]["code"], -32602)
        self.assertTrue(send("tools/call", name="issues.get", arguments={"uid": "N1"})["result"]["isError"])
        self.assertTrue(
            send("tools/call", name="issues.resolve_location", arguments={"uid": "GROUP-07", "repo": "x"})[
                "result"
            ]["isError"]
        )
        self.assertEqual(send("not_a_method")["error"]["code"], -32601)
        self.assertEqual(send("ping")["result"], {})

    def test_malformed_frames_and_notifications(self):
        s = mcp_server.Protocol(Service())
        out = io.BytesIO()
        inp = (
            b"not-json\n[]\n"
            + b"x" * (standard.MAX_BYTES + 10)
            + b'\n{"jsonrpc":"2.0","method":"ping","id":19}\n'
        )
        mcp_server.serve(s, io.BytesIO(inp), out)
        values = [json.loads(v) for v in out.getvalue().splitlines()]
        self.assertEqual([v["error"]["code"] for v in values[:-1]], [-32700, -32600, -32600])
        self.assertEqual(values[-1]["id"], 19)
        self.assertIsNone(
            s.handle({"jsonrpc": "2.0", "method": "tools/call", "params": {"name": "reports.submit"}})
        )

    def test_client_config_and_redaction(self):
        for name in ("standard", "portable"):
            config = review.config(ROOT, "submit", name)
            entry = config["mcpServers"]["kiyori-reports-submit"]
            self.assertTrue(Path(entry["command"]).is_absolute())
            self.assertIn(str(ROOT / "tools/mcp_server.py"), entry["args"])
        with self.assertRaises(ValueError):
            review.config(ROOT, "maintain")
        out = mcp_server.scrub(
            {
                "test": "password=" + "z" * 20 + " D:/Users/Test/path.txt",
                "schema": "https://json-schema.org/draft/2020-12/schema",
            }
        )
        self.assertNotIn("zzz", out["test"])
        self.assertNotIn("Users", out["test"])
        self.assertTrue(out["schema"].startswith("https://"))

    def test_real_stdio_cross_mode_roundtrip_and_cli(self):
        import shutil

        def launch(root, mode, ops, allow=True):
            entry = root / "tools/mcp_server.py"
            args = [sys.executable, "-I", "-B", str(entry), "--mode", mode, "--names", "portable"]
            if mode == "maintain" and allow:
                args.append("--allow-maintenance")
            messages = [
                {
                    "id": "hello",
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2025-11-25",
                        "clientInfo": {"name": "test", "version": "1"},
                        "capabilities": {},
                    },
                },
                {"method": "notifications/initialized"},
                {"id": "tools", "method": "tools/list"},
            ]
            messages.extend(
                {"id": i, "method": "tools/call", "params": {"name": name, "arguments": fields}}
                for i, (name, fields) in enumerate(ops)
            )
            lines = b"".join(standard.canonical(dict(v, jsonrpc="2.0")) for v in messages)
            proc = subprocess.run(args, input=lines, capture_output=True, cwd=root, timeout=40)
            if not allow:
                self.assertNotEqual(proc.returncode, 0)
                self.assertFalse(proc.stdout)
                return
            self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf8", errors="replace"))
            data = [json.loads(line) for line in proc.stdout.splitlines()]
            self.assertEqual(len(data), len(ops) + 2)
            self.assertEqual(data[0]["result"]["protocolVersion"], "2025-11-25")
            self.assertTrue(all("." not in x["name"] for x in data[1]["result"]["tools"]))
            return data[2:]

        def result(packet):
            self.assertFalse(packet["result"]["isError"], str(packet)[:280])
            return json.loads(packet["result"]["content"][0]["text"])

        with sandbox() as (root, _):
            for path in (ROOT / "tools").glob("*.py"):
                shutil.copyfile(path, root / "tools" / path.name)
            data = dict(report=fixture(True))
            before = baseline(root)
            launch(root, "maintain", [], allow=False)
            checked, denied = launch(root, "read", [("reports_validate", data), ("reports_submit", data)])
            self.assertTrue(result(checked)["valid"])
            self.assertEqual(denied["error"]["code"], -32602)
            self.assertEqual(before, baseline(root))
            posted, denied = launch(root, "submit", [("reports_submit", data), ("reports_import", {})])
            self.assertEqual(denied["error"]["code"], -32602)
            receipt = result(posted)
            self.assertEqual(receipt["digest"], standard.token(data["report"]))
            approved, details = launch(
                root,
                "maintain",
                [
                    ("reports_import", dict(batch=KEY, digest=receipt["digest"])),
                    ("issues_get", dict(uid=UID)),
                ],
            )
            self.assertEqual(result(approved)["status"], "imported")
            self.assertEqual(result(details)["record"]["uid"], UID)
            seq = launch(
                root, "read", [("issues_handoff", dict(uid=UID)), ("issues_search", dict(symbol="apply"))]
            )
            self.assertIn("验收清单", result(seq[0])["acceptance"])
            self.assertEqual(result(seq[1])["total"], 2)
            cli = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    "-X",
                    "utf8",
                    "-B",
                    str(root / "tools/review.py"),
                    "find",
                    "--symbol",
                    "apply",
                ],
                cwd=root,
                capture_output=True,
                timeout=30,
            )
            self.assertEqual(cli.returncode, 0, cli.stderr)
            self.assertEqual(json.loads(cli.stdout)["total"], 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
