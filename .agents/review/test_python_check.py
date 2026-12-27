"""Offline replay tests. TEST_CODEX_SANDBOX=/absolute/path/to/codex also runs the Mac integration."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import python_check as check

HERE = Path(__file__).resolve().parent
CAFE = HERE.parent / "handoff" / "planted_fault.py"
REAL = os.getenv("TEST_CODEX_SANDBOX")


class Replay(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.source = Path(work.name).resolve() / "project"
        self.source.mkdir()
        (self.source / "test_sample.py").write_text("raise RuntimeError('never run outside sandbox')\n")
        self.copy, self.code = self.freeze(self.source)

    def freeze(self, source):
        out = subprocess.check_output([sys.executable, "-B", str(HERE / "scratch.py"), "make", str(source)], text=True)
        path, code = out.splitlines()[:2]
        self.addCleanup(shutil.rmtree, Path(path).parent)
        home = subprocess.run(["/usr/bin/getconf", "DARWIN_USER_TEMP_DIR"], capture_output=True, text=True).stdout.strip() if sys.platform == "darwin" else ""
        if home and Path(tempfile.gettempdir()).resolve() != Path(home).resolve():
            self.skipTest("the temp folder is moved here, so a copy can't be trusted. Run it outside the sandbox")
        return Path(path).resolve(), code.split()[1]

    def invoke(self, name="test_sample.py", code=None):
        with patch.object(sys, "platform", "darwin"):
            return check.main(str(self.copy), code or self.code, name)

    def test_non_project_or_missing_test(self):
        with patch.object(check, "replay") as run:
            for bad in ("../test_sample.py", "sample.py", "test_missing.py", "-c", "test_sample.py;true"):
                with self.assertRaises(ValueError):
                    self.invoke(bad)
            run.assert_not_called()

    def test_wrong_code_or_modified_copy(self):
        with patch.object(check, "replay") as run:
            with self.assertRaises(ValueError):
                self.invoke(code="0" * 10)
            (self.copy / "test_sample.py").write_text("print(1)")
            with self.assertRaises(ValueError):
                self.invoke()
            run.assert_not_called()

    def test_extra_file(self):
        (self.copy / "unexpected.py").touch()
        with patch.object(check, "replay") as run:
            with self.assertRaises(ValueError):
                self.invoke()
            run.assert_not_called()

    def test_stale_before(self):
        (self.source / "test_sample.py").write_text("new")
        with patch.object(check, "replay") as run:
            with self.assertRaises(ValueError):
                self.invoke()
            run.assert_not_called()

    def test_stale_after(self):
        def changed(*args):
            (self.source / "test_sample.py").write_text("new")
            return 0, None
        with patch.object(check, "replay", changed):
            with self.assertRaises(ValueError):
                self.invoke()

    def test_incomplete_probe(self):
        with patch.object(check.handoff, "CODEX", "/usr/bin/true"), patch.object(check.socket, "socket"):
            with self.assertRaises(ValueError):
                self.invoke()

    @unittest.skipUnless(sys.platform == "darwin" and REAL and os.path.isfile(REAL), "optional real Mac sandbox")
    def test_real_mac(self):
        for fixed in (False, True):
            example = self.source.parent / ("fixed" if fixed else "broken")
            subprocess.check_output([sys.executable, "-B", str(CAFE), "make", str(example)] + (["fixed"] if fixed else []))
            copy, code = self.freeze(example)
            r = subprocess.run([sys.executable, "-B", str(HERE / "python_check.py"), str(copy), code, "test_price.py"],
                               env={**os.environ, "HQ_HANDOFF_CODEX": REAL}, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0 if fixed else 1, r.stdout + r.stderr)
            self.assertIn(code, r.stdout)
            self.assertRegex(r.stdout, r"RECEIPT [a-f0-9]{10}\n$")
            self.assertEqual(list(copy.glob("__pycache__")), [])


if __name__ == "__main__":
    unittest.main()
