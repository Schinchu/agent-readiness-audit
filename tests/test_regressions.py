"""Regression tests for bugs found in the 2026-12 review, plus a test that runs the demo."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from _support import ROOT, run_json, run_script

DEMO = ROOT / "demo" / "run_demo.py"

ATOM = """<feed xmlns="http://www.w3.org/2005/Atom" xmlns:g="http://base.google.com/ns/1.0"><entry>
<g:id>1</g:id><title>T</title><summary>Some description</summary><link href="https://x.example/1"/>
<g:image_link>https://x.example/i.jpg</g:image_link><g:availability>in_stock</g:availability>
<g:price>1.00 USD</g:price></entry></feed>"""


class TestRegressions(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def write(self, name, text):
        p = self.tmp / name
        p.write_text(text, encoding="utf-8")
        return p

    def check(self, report, cid):
        return next(c for c in report["checks"] if c["id"] == cid)

    def test_jsonl_line_that_is_not_an_object_is_bad_input_not_a_traceback(self):
        f = self.write("bad.jsonl", '{"item_id": "1"}\n[1, 2]\n')
        data, code = run_json("--acp-feed", f)
        self.assertEqual(code, 2)
        self.assertIn("line 2", data["error"])

    def test_json_array_feed_is_read(self):
        f = self.write("feed.json", json.dumps([{"item_id": "1", "title": "T"}]))
        data, code = run_json("--acp-feed", f)
        self.assertEqual(self.check(data, "acp_feed")["rows"], 1)

    def test_json_array_of_non_objects_is_bad_input(self):
        f = self.write("feed.json", "[1, 2]")
        _, code = run_json("--acp-feed", f)
        self.assertEqual(code, 2)

    def test_atom_link_href_and_summary_count_as_link_and_description(self):
        f = self.write("atom.xml", ATOM)
        data, _ = run_json("--feed", f)
        missing = self.check(data, "merchant_feed")["required_missing"]
        self.assertEqual(missing["link"], 0)
        self.assertEqual(missing["description"], 0)

    def test_xml_with_doctype_is_refused(self):
        f = self.write("bomb.xml", '<?xml version="1.0"?><!DOCTYPE l [<!ENTITY a "aaaa">]><rss><channel>'
                                    "<item><title>&a;</title></item></channel></rss>")
        data, code = run_json("--feed", f)
        self.assertEqual(code, 2)
        self.assertIn("DOCTYPE", data["error"])

    def test_image_alt_inside_a_button_names_it(self):
        f = self.write("b.html", '<html lang="en"><body><main><h1>x</h1>'
                                  '<button><img src="a.png" alt="Add to cart"></button></main></body></html>')
        data, _ = run_json("--html", f, "--min-text", "1")
        self.assertEqual(self.check(data, "accessibility_basics")["status"], "pass")

    def test_button_with_no_name_still_warns(self):
        f = self.write("b.html", '<html lang="en"><body><main><h1>x</h1>'
                                  '<button><img src="a.png" alt=""></button></main></body></html>')
        data, _ = run_json("--html", f, "--min-text", "1")
        self.assertEqual(self.check(data, "accessibility_basics")["status"], "warn")


class TestDemo(unittest.TestCase):
    def test_demo_goes_from_not_ready_to_ready(self):
        code, out, err = run_script(script=DEMO)
        self.assertEqual(code, 0, err)
        self.assertIn("NOT_READY", out)
        self.assertIn("Agent readiness: READY", out)

    def test_demo_json_verdicts(self):
        code, out, _ = run_script("--json", script=DEMO)
        self.assertEqual(code, 0)
        self.assertIn("exit 1  not_ready", out)
        self.assertIn("exit 0  ready", out)


if __name__ == "__main__":
    unittest.main()
