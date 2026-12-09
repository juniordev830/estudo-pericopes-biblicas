import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")
SAMPLE = {"referencia": "Passagem fictícia", "inicio": 1, "fim": 2,
          "blocos": [{"inicio": 1, "fim": 1, "observacao": "Nota fictícia"}]}


def cli(payload, *options):
    return subprocess.run([sys.executable, str(APP), "-", *options],
                          input=json.dumps(payload).encode("ascii"),
                          capture_output=True, timeout=10)


class UnicodeExportacaoTest(unittest.TestCase):
    def test_recusa_referencia_incompleta_sem_saida_nos_formatos(self):
        for arguments in ((), ("--csv",), ("--csv-sobreposicoes",)):
            with self.subTest(arguments=arguments):
                result = cli({**SAMPLE, "referencia": chr(0xD800)}, *arguments)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertNotIn(b"Traceback", result.stderr)
                self.assertIn(b"UTF-8", result.stderr)

    def test_diagnostica_texto_incompleto_no_bloco(self):
        block = {**SAMPLE["blocos"][0], "observacao": chr(0xDC00)}
        result = cli({**SAMPLE, "blocos": [block]}, "--diagnostico")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"Bloco 1", result.stderr)
        self.assertIn(b"UTF-8", result.stderr)

    def test_preserva_acentos_e_pares_json_validos(self):
        value = "Passagem fictícia " + chr(0x1F4D6)
        result = cli({**SAMPLE, "referencia": value})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["referencia"], value)
        csv = cli({**SAMPLE, "referencia": value}, "--csv")
        self.assertEqual(csv.returncode, 0, csv.stderr)
        self.assertIn(value.encode("utf-8"), csv.stdout)
