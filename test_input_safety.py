import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

APP = Path(__file__).with_name("app.py")


class SafeInputTest(unittest.TestCase):
    def test_fifo_without_writer_is_rejected_promptly(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("FIFO requires POSIX")
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "study.json"
            os.mkfifo(target)
            result = subprocess.run([sys.executable, str(APP), str(target)],
                                    capture_output=True, timeout=2)
            self.assertEqual(result.returncode, 2)
            self.assertIn(b"regular", result.stderr)
            self.assertEqual(result.stdout, b"")

    def test_errors_do_not_disclose_path_or_arbitrary_duplicate_key(self):
        marker = "PRIVATE_MARKER_123"
        cases = [(str(APP.parent / marker), None),
                 ("-", ('{"%s":1,"%s":2}' % (marker, marker)).encode())]
        for source, payload in cases:
            with self.subTest(source=source):
                result = subprocess.run([sys.executable, str(APP), source],
                                        input=payload, capture_output=True, timeout=3)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn(marker.encode(), result.stderr)
                self.assertEqual(result.stdout, b"")

    def test_regular_path_and_stdin_remain_equivalent(self):
        payload = json.dumps({"referencia": "Exemplo fictício", "inicio": 1,
                              "fim": 2, "blocos": []}).encode()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "study.json"
            target.write_bytes(payload)
            before = target.read_bytes()
            command = [sys.executable, str(APP)]
            direct = subprocess.check_output(command + [str(target)])
            piped = subprocess.check_output(command + ["-"], input=payload)
            self.assertEqual(direct, piped)
            self.assertEqual(target.read_bytes(), before)
