"""Tests for skills/mr-to-sub-issues/render.py, run as a command like the agent runs it."""

import copy
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

RENDER = pathlib.Path(__file__).resolve().parent.parent / "skills" / "mr-to-sub-issues" / "render.py"


def sub_issue(id, **over):
    t = {"id": id, "title": f"Sub-issue {id}", "delivers": f"Delivers {id}", "criteria": ["It works"],
         "blocked_by": [], "status": "open", "answer": "", "issue": ""}
    t.update(over)
    return t


def valid():
    return {"title": "Split it", "source": "o/r#42", "round": 2, "summary": "Read as yes",
            "sub_issues": [
                sub_issue(1, status="accepted", issue=101),
                sub_issue(2, blocked_by=[1]),
                sub_issue(3, status="dropped", answer="merged into 5"),
                sub_issue(4, status="dropped", answer="split into 5 and 6"),
                sub_issue(5, blocked_by=[1], status="accepted"),
            ]}


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = pathlib.Path(self.dir.name) / "sub-issues.json"
        self.page = self.path.with_suffix(".html")

    def run_render(self, data, env=None):
        text = data if isinstance(data, str) else json.dumps(data)
        self.path.write_text(text, encoding="utf-8")
        return subprocess.run([sys.executable, str(RENDER), str(self.path)],
                              capture_output=True, text=True, env=env)

    def refused(self, data, *needles):
        r = self.run_render(data)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(self.page.exists())
        for n in needles:
            self.assertIn(n, r.stderr)
        return r


class Accepts(Case):
    def test_valid_file_writes_page_and_prints_path(self):
        r = self.run_render(valid())
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(self.page.exists())
        self.assertIn(str(self.page), r.stdout)

    def test_page_holds_the_data(self):
        self.run_render(valid())
        m = re.search(r'<script type="application/json" id="data">(.*?)</script>',
                      self.page.read_text(encoding="utf-8"), re.S)
        self.assertEqual(json.loads(m.group(1)), valid())

    def test_page_template_shows_the_three_groups_and_blocks(self):
        self.run_render(valid())
        html = self.page.read_text(encoding="utf-8")
        for word in ("Open sub-issues", "Accepted", "Dropped", "blocks"):
            self.assertIn(word, html)

    def test_page_has_the_reply_controls_and_language(self):
        self.run_render(valid())
        html = self.page.read_text(encoding="utf-8")
        for word in ("Copy reply", "Accept the undecided ones", "Edit blockers", "Split", "Drop",
                     "would make a circle", "yes to ${", "split ${", "drop ${", "blocked by", "open`"):
            self.assertIn(word, html)

    def test_script_end_tag_stays_in_data(self):
        d = valid()
        d["sub_issues"][0]["delivers"] = "x </script><script>alert(1)</script>"
        self.run_render(d)
        html = self.page.read_text(encoding="utf-8")
        self.assertEqual(html.count("</script>"), 2)
        m = re.search(r'id="data">(.*?)</script>', html, re.S)
        self.assertEqual(json.loads(m.group(1))["sub_issues"][0]["delivers"], d["sub_issues"][0]["delivers"])

    def test_windows_path_when_wslpath_exists(self):
        bindir = pathlib.Path(self.dir.name) / "bin"
        bindir.mkdir()
        fake = bindir / "wslpath"
        fake.write_text("#!/bin/sh\necho 'C:\\\\fake\\\\sub-issues.html'\n")
        fake.chmod(0o755)
        r = self.run_render(valid(), env={"PATH": f"{bindir}:/usr/bin:/bin"})
        self.assertIn("From Windows: C:", r.stdout)

    def test_no_windows_path_without_wslpath(self):
        r = self.run_render(valid(), env={"PATH": "/nonexistent"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("From Windows", r.stdout)


class Refuses(Case):
    def mutate(self, fn):
        d = copy.deepcopy(valid())
        fn(d)
        return d

    def test_not_json(self):
        self.refused("{nope", "Can't read")

    def test_missing_top_level_field(self):
        self.refused(self.mutate(lambda d: d.pop("title")), '"title"')

    def test_missing_delivers(self):
        self.refused(self.mutate(lambda d: d["sub_issues"][1].pop("delivers")), "sub-issue 2", '"delivers"')

    def test_blank_title(self):
        self.refused(self.mutate(lambda d: d["sub_issues"][1].update(title="  ")), "sub-issue 2", '"title"')

    def test_dropped_sub_issue_may_lack_delivers(self):
        d = self.mutate(lambda d: d["sub_issues"][2].pop("delivers"))
        self.assertEqual(self.run_render(d).returncode, 0)

    def test_dropped_sub_issue_needs_only_an_id_and_status(self):
        d = self.mutate(lambda d: [d["sub_issues"][2].pop(k) for k in ("criteria", "blocked_by")])
        r = self.run_render(d)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_dropped_sub_issue_with_blockers_is_not_checked(self):
        d = self.mutate(lambda d: d["sub_issues"][2].update(blocked_by=[3, 99]))
        self.assertEqual(self.run_render(d).returncode, 0)

    def test_live_sub_issue_still_needs_blocked_by_and_criteria(self):
        self.refused(self.mutate(lambda d: d["sub_issues"][1].pop("blocked_by")), "sub-issue 2", '"blocked_by"')
        self.refused(self.mutate(lambda d: d["sub_issues"][1].pop("criteria")), "sub-issue 2", '"criteria"')

    def test_duplicate_id(self):
        self.refused(self.mutate(lambda d: d["sub_issues"][1].update(id=1)), "sub-issue 1", "used twice")

    def test_nonexistent_blocker(self):
        self.refused(self.mutate(lambda d: d["sub_issues"][1].update(blocked_by=[99])), "sub-issue 2", "99")

    def test_blocked_by_itself(self):
        self.refused(self.mutate(lambda d: d["sub_issues"][1].update(blocked_by=[2])), "sub-issue 2", "itself")

    def test_circle_of_three(self):
        def f(d):
            d["sub_issues"][0].update(blocked_by=[5], issue="", status="open")
            d["sub_issues"][1].update(blocked_by=[1])
            d["sub_issues"][4].update(blocked_by=[2], status="open")
        self.refused(self.mutate(f), "circle")

    def test_open_sub_issue_blocked_by_dropped(self):
        self.refused(self.mutate(lambda d: d["sub_issues"][1].update(blocked_by=[3])), "sub-issue 2", "dropped")

    def test_issue_on_open_sub_issue(self):
        self.refused(self.mutate(lambda d: d["sub_issues"][1].update(issue=7)), "sub-issue 2", "issue")

    def test_issue_on_dropped_sub_issue(self):
        self.refused(self.mutate(lambda d: d["sub_issues"][2].update(issue=7)), "sub-issue 3", "issue")

    def test_bad_status(self):
        self.refused(self.mutate(lambda d: d["sub_issues"][1].update(status="maybe")), "sub-issue 2", "status")

    def test_bad_criteria_type(self):
        self.refused(self.mutate(lambda d: d["sub_issues"][1].update(criteria="x")), "sub-issue 2", "criteria")

    def test_several_problems_at_once(self):
        def f(d):
            d["sub_issues"][1].update(blocked_by=[99], issue=7)
            d["sub_issues"][2].pop("title")
            d["sub_issues"][4].update(blocked_by=[5])
        r = self.refused(self.mutate(f), "sub-issue 2", "99", "issue", "sub-issue 5", "itself")
        self.assertGreaterEqual(r.stderr.count("\n- "), 3)


if __name__ == "__main__":
    unittest.main()
