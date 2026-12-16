import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent


class ValidarCliTest(unittest.TestCase):
    def test_validacao_silenciosa_preserva_arquivo_e_rejeita_bloco_invalido(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "estudo.json"
            data = json.loads((ROOT / "exemplo.json").read_bytes())
            for invalid in (False, True):
                if invalid:
                    data["blocos"][0]["fim"] = data["fim"] + 1
                raw = json.dumps(data).encode("utf-8")
                path.write_bytes(raw)
                result = subprocess.run(
                    [sys.executable, ROOT / "app.py", path, "--validar"],
                    capture_output=True, check=False,
                )
                self.assertEqual(result.returncode, 2 if invalid else 0)
                self.assertFalse(result.stdout)
                self.assertEqual(bool(result.stderr), invalid)
                self.assertEqual(path.read_bytes(), raw)

    def test_validacao_recusa_opcao_que_exige_relatorio(self):
        result = subprocess.run(
            [sys.executable, ROOT / "app.py", "-", "--validar", "--falhar-se-incompleta"],
            input=b"", capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)
        self.assertIn(b"--validar", result.stderr)
