import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")


def cli(blocos, *args):
    return subprocess.run(
        [sys.executable, str(APP), "-", *args],
        input=json.dumps({"referencia": "Passagem de teste", "inicio": 1,
                          "fim": 2, "blocos": blocos}),
        capture_output=True, text=True,
    )


class CoberturaCliTest(unittest.TestCase):
    def test_relatorio_incompleto_tem_saida_util_e_codigo_um(self):
        blocos = [{"inicio": 1, "fim": 1, "observacao": "Nota de teste"}]
        baseline = cli(blocos, "--diagnostico")
        report = cli(blocos, "--diagnostico", "--falhar-se-incompleta")
        self.assertEqual(report.returncode, 1, report.stderr)
        self.assertEqual(report.stdout, baseline.stdout)
        self.assertEqual(json.loads(report.stdout)["sem_observacao"], [2])

    def test_cobertura_completa_passa_e_arquivo_invalido_continua_com_codigo_dois(self):
        blocos = [{"inicio": 1, "fim": 2, "observacao": "Nota de teste"}]
        complete = cli(blocos, "--falhar-se-incompleta")
        self.assertEqual(complete.returncode, 0, complete.stderr)
        self.assertEqual(json.loads(complete.stdout)["sem_observacao"], [])
        invalid = cli([{"inicio": 1, "fim": 3, "observacao": "Fora da faixa"}],
                      "--falhar-se-incompleta")
        self.assertEqual(invalid.returncode, 2)
        self.assertEqual(invalid.stdout, "")
        ambiguous = cli(blocos, "--csv-observacoes", "--falhar-se-incompleta")
        self.assertEqual(ambiguous.returncode, 2)
        self.assertEqual(ambiguous.stdout, "")
