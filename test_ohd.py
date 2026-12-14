#!/usr/bin/env python3
"""Smoke tests for ohd_transcripts.py. Standard library only.

    python3 test_ohd.py

Copies the scripts into a temporary folder first, so this repo's own output/ and .ohd-site
are never touched. Converting needs Node.js; that part is skipped without it.
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.path.join(HERE, "examples", "sample-interview.txt")
HAS_NODE = shutil.which("node") is not None


class OHDTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = os.path.join(self.tmp, "tools")
        os.makedirs(self.repo)
        for name in ("ohd_transcripts.py", "cli.js"):
            shutil.copy(os.path.join(HERE, name), self.repo)
        shutil.copytree(os.path.join(HERE, "js"), os.path.join(self.repo, "js"))
        self.site = os.path.join(self.tmp, "site")
        os.makedirs(os.path.join(self.site, "_data"))
        open(os.path.join(self.site, "_config.yml"), "w").close()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def ohd(self, *args, cwd=None, ok=True):
        result = subprocess.run([sys.executable, os.path.join(self.repo, "ohd_transcripts.py")] + list(args),
                                cwd=cwd or self.tmp, capture_output=True, text=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def site_of(self, *args, cwd=None):
        return json.loads(self.ohd("site", *args, cwd=cwd).stdout)

    def test_default_is_output(self):
        info = self.site_of()
        self.assertEqual(info["site"], os.path.join(self.repo, "output"))
        self.assertTrue(info["is_output"])

    def test_explicit_site(self):
        self.assertEqual(os.path.realpath(self.site_of("--site", self.site)["site"]), os.path.realpath(self.site))

    def test_current_folder_is_site(self):
        info = self.site_of(cwd=self.site)
        self.assertEqual(os.path.realpath(info["site"]), os.path.realpath(self.site))
        self.assertEqual(info["chosen_by"], "current folder")

    def test_saved_site(self):
        self.ohd("site", self.site)
        self.assertTrue(os.path.exists(os.path.join(self.repo, ".ohd-site")))
        self.assertEqual(self.site_of()["chosen_by"], "saved in .ohd-site")
        self.ohd("site", "--clear")
        self.assertTrue(self.site_of()["is_output"])

    @unittest.skipUnless(HAS_NODE, "needs Node.js")
    def test_convert_split_validate(self):
        out = json.loads(self.ohd("rows", SAMPLE, "--id", "sample", "--site", self.site).stdout)
        self.assertEqual(out["lines"], 12)
        self.assertEqual(sorted(out["speakers"]), ["LEE", "RIVERA"])
        path = os.path.join(self.site, "_data", "transcripts", "sample.csv")
        with open(path, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(list(rows[0].keys()), ["speaker", "words", "tags", "timestamp"])
        # refuses to overwrite without --overwrite
        self.assertNotEqual(self.ohd("rows", SAMPLE, "--id", "sample", "--site", self.site, ok=False).returncode, 0)
        self.ohd("split", "--all", "--dry-run", "--site", self.site)
        self.ohd("number", "sample", "--site", self.site)
        self.ohd("validate", "--site", self.site)
        # nothing was written to the default output/
        self.assertFalse(os.path.exists(os.path.join(self.repo, "output")))

    @unittest.skipUnless(HAS_NODE, "needs Node.js")
    def test_convert_into_output(self):
        self.ohd("rows", SAMPLE, "--id", "sample")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "output", "_data", "transcripts", "sample.csv")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
