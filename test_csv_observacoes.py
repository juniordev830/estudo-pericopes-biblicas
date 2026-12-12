import csv
import io
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class CsvObservacoesCliTest(unittest.TestCase):
    def executar(self, blocos, *opcoes):
        entrada = {"referencia": "João 15:1–8", "inicio": 1, "fim": 8, "blocos": blocos}
        return subprocess.run(
            [sys.executable, str(ROOT / "app.py"), "-", "--csv-observacoes", *opcoes],
            input=json.dumps(entrada).encode("utf-8"),
            capture_output=True,
            env={**os.environ, 'LC_ALL': 'C'},
        )

    def ler_linhas(self, processo):
        self.assertEqual(processo.returncode, 0, processo.stderr.decode("utf-8"))
        return list(csv.reader(io.StringIO(processo.stdout.decode("utf-8")), delimiter=";"))

    def test_exporta_os_blocos_na_ordem_do_roteiro_sem_unir_sobreposicoes(self):
        processo = self.executar([
            {"inicio": 5, "fim": 8, "observacao": 'Rever a expressão "dar fruto"; v. 5.\nDiscutir em classe.'},
            {"inicio": 1, "fim": 5, "observacao": "Identificar as imagens."},
        ])
        self.assertEqual(self.ler_linhas(processo), [
            ["referencia", "inicio", "fim", "observacao"],
            ["João 15:1–8", "5", "8", 'Rever a expressão "dar fruto"; v. 5.\nDiscutir em classe.'],
            ["João 15:1–8", "1", "5", "Identificar as imagens."],
        ])

    def test_sem_blocos_exporta_apenas_o_cabecalho(self):
        self.assertEqual(self.ler_linhas(self.executar([])), [
            ["referencia", "inicio", "fim", "observacao"],
        ])

    def test_nao_publica_parte_do_roteiro_quando_um_bloco_e_invalido(self):
        processo = self.executar([
            {"inicio": 1, "fim": 5, "observacao": "Anotação válida."},
            {"inicio": 8, "fim": 9, "observacao": "Anotação fora da perícope."},
        ])
        self.assertEqual(processo.returncode, 2)
        self.assertEqual(processo.stdout, b"")
        self.assertIn("Bloco 2:", processo.stderr.decode("utf-8"))

    def test_nao_combina_com_outros_formatos(self):
        for opcao in ("--csv", "--csv-sobreposicoes", "--diagnostico"):
            with self.subTest(opcao=opcao):
                processo = self.executar([], opcao)
                self.assertEqual(processo.returncode, 2)
                self.assertEqual(processo.stdout, b"")
                self.assertIn(b"not allowed with argument", processo.stderr)
