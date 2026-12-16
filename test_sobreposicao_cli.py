import json
from pathlib import Path
import subprocess
import sys
import unittest

APP = Path(__file__).with_name("app.py")


class SobreposicaoCliTest(unittest.TestCase):
    def executar(self, blocos, *flags):
        data = {"referencia": "Teste 1:1–3", "inicio": 1, "fim": 3, "blocos": [
            {"inicio": inicio, "fim": fim, "observacao": "Nota fictícia"}
            for inicio, fim in blocos
        ]}
        return subprocess.run(
            [sys.executable, str(APP), "-", *flags], input=json.dumps(data),
            capture_output=True, text=True, encoding="utf-8",
        )

    def test_falha_sem_mudar_json_padrao_ou_resumo(self):
        blocos = [(1, 2), (2, 3)]
        for flags in [(), ("--resumo",), ("--diagnostico",)]:
            with self.subTest(flags=flags):
                original = self.executar(blocos, *flags)
                estrito = self.executar(blocos, *flags, "--falhar-se-sobreposta")
                self.assertEqual(original.returncode, 0, original.stderr)
                self.assertEqual(estrito.returncode, 1, estrito.stderr)
                self.assertEqual(estrito.stdout, original.stdout)
                self.assertEqual(estrito.stderr, "")

    def test_permite_lacunas_e_combina_com_cobertura_estrita(self):
        blocos = [(1, 1), (3, 3)]
        self.assertEqual(self.executar(blocos, "--falhar-se-sobreposta").returncode, 0)
        self.assertEqual(self.executar(
            blocos, "--falhar-se-sobreposta", "--falhar-se-incompleta"
        ).returncode, 1)
        invalid = self.executar(blocos, "--csv", "--falhar-se-sobreposta")
        self.assertEqual(invalid.returncode, 2)
        self.assertEqual(invalid.stdout, "")
