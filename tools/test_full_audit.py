"""Regression tests for the immutable 2026-12-26 audit shipment."""

from unittest import TestCase

from archive_store import ROOT, read_json
from full_audit import tables
from readers import audit_markdown


class FullAuditTests(TestCase):
    def test_source_lines_and_escaped_pipe(self):
        raw = b"## 4. Findings\n| F01-01 | P2 | a\\|b | c | d | e | f |\n"
        self.assertEqual(list(tables({"a": raw}, "a")), [("4", 2, ["F01-01", "P2", "a|b", "c", "d", "e", "f"])])

    def test_inert_anchors(self):
        source = '<a id="plan"></a>\n\n## Plan\n| <a id="w001"></a>W001 | text |\n<a onclick="bad()"></a>'
        text, aliases = audit_markdown(source)
        self.assertEqual(aliases, {"plan": "L3", "w001": "L4"})
        self.assertEqual(text.splitlines()[3], "| W001 | text |")
        self.assertIn('onclick="bad()"', text)  # still escaped by the HTML-disabled Markdown renderer
        with self.assertRaises(ValueError):
            audit_markdown(source + '\n<a id="plan"></a>\n## Another')

    def test_cross_references(self):
        items = read_json(ROOT / "_tracking/issues.json")["items"]
        rows = {r["id"]: r for r in items if r["batch"] == "20261226-full-audit"}
        self.assertEqual(len(rows), 779)
        self.assertTrue(all(r["line"] == r["endLine"] for r in rows.values()))
        self.assertEqual(rows["F44-01"]["line"], 91)
        self.assertEqual(set(rows["F44-01"]["auditLinks"]), {"G345", "W001", "V44-01", "V44-04"})
        # Hidden directories remain searchable as evidence, outside the live source reader.
        self.assertIn(".github/workflows/pr-check.yml:36", rows["F44-01"]["details"]["原表定位"])
        self.assertEqual(rows["F44-01"]["code"], [])
        self.assertTrue(rows["F01-01"]["code"][0]["path"].endswith("/GenerateShellStringsTask.kt"))
        self.assertEqual(rows["F03-01"]["details"]["主组"], rows["F05-08"]["details"]["主组"])
        self.assertNotIn("主组", rows["F100-01"]["details"])
        self.assertNotIn("建议工单", rows["F01-04"]["details"])
