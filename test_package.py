import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from tools.package_release import FILES, build


class LocalPackageTest(unittest.TestCase):
    def test_package_reproducible_and_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first, second = root / "first.zip", root / "second.zip"
            build(first)
            build(second)
            original = first.read_bytes()
            self.assertEqual(original, second.read_bytes())
            with self.assertRaises(FileExistsError):
                build(first)
            self.assertEqual(first.read_bytes(), original)
            extracted = root / "source"
            with zipfile.ZipFile(first) as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(archive.namelist(), sorted((*FILES, "SHA256SUMS")))
                archive.extractall(extracted)
            for line in (extracted / "SHA256SUMS").read_text().splitlines():
                digest, name = line.split("  ", 1)
                self.assertEqual(hashlib.sha256((extracted / name).read_bytes()).hexdigest(), digest)
            command = [sys.executable, "app.py"]
            def run(*args, data=None):
                return subprocess.run(command + list(args), cwd=extracted, input=data,
                                      capture_output=True, timeout=5)
            self.assertEqual(run("--version").stdout.strip(), b"0.1.0")
            source = extracted / "exemplo.json"
            before = source.read_bytes()
            result = run("exemplo.json", "--resumo", "--falhar-se-incompleta")
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(json.loads(result.stdout)["faltantes"], 1)
            fixture = json.loads(before)
            fixture["blocos"].append({"inicio": 4, "fim": 4, "observacao": "Fictício"})
            changed = json.dumps(fixture).encode()
            result = run("-", "--resumo", "--falhar-se-incompleta", data=changed)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["cobertura_percentual"], 100.0)
            csv = run("-", "--csv-observacoes", "--sem-texto", data=changed)
            self.assertEqual(csv.returncode, 0)
            self.assertNotIn("Fictício".encode(), csv.stdout)
            self.assertEqual(source.read_bytes(), before)
