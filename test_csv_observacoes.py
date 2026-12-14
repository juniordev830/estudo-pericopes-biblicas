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

    def test_filtra_blocos_que_contem_o_versiculo_sem_reescrever_intervalos(self):
        blocos = [
            {"inicio": 5, "fim": 8, "observacao": "Final"},
            {"inicio": 1, "fim": 5, "observacao": "Começo"},
            {"inicio": 6, "fim": 7, "observacao": "Outro"},
        ]
        self.assertEqual(self.ler_linhas(self.executar(blocos, "--versiculo", "5")), [
            ["referencia", "inicio", "fim", "observacao"],
            ["João 15:1–8", "5", "8", "Final"],
            ["João 15:1–8", "1", "5", "Começo"],
        ])
        self.assertEqual(self.ler_linhas(self.executar(blocos[:1], "--versiculo", "4")), [
            ["referencia", "inicio", "fim", "observacao"],
        ])

    def test_valida_filtro_e_blocos_que_ficariam_de_fora(self):
        fora = self.executar([], "--versiculo", "9")
        self.assertEqual(fora.returncode, 2)
        self.assertEqual(fora.stdout, b"")
        self.assertIn("fora da perícope", fora.stderr.decode("utf-8"))
        invalido = self.executar([
            {"inicio": 1, "fim": 1, "observacao": "Anotação para exportar."},
            {"inicio": 7, "fim": 8, "observacao": " "},
        ], "--versiculo", "1")
        self.assertEqual(invalido.returncode, 2)
        self.assertEqual(invalido.stdout, b"")
        self.assertIn(b"Bloco 2:", invalido.stderr)
        outro_formato = subprocess.run(
            [sys.executable, str(ROOT / "app.py"), "-", "--csv", "--versiculo", "1"],
            input=b"{}", capture_output=True,
        )
        self.assertEqual(outro_formato.returncode, 2)
        self.assertEqual(outro_formato.stdout, b"")
        self.assertIn(b"--csv-observacoes", outro_formato.stderr)

    def test_filtra_blocos_que_intersectam_a_faixa_inclusiva(self):
        blocos = [
            {"inicio": 6, "fim": 8, "observacao": "Toca no fim"},
            {"inicio": 1, "fim": 3, "observacao": "Toca no início"},
            {"inicio": 4, "fim": 5, "observacao": "Dentro"},
            {"inicio": 2, "fim": 7, "observacao": "Contém a seleção"},
            {"inicio": 2, "fim": 2, "observacao": "Antes"},
            {"inicio": 7, "fim": 7, "observacao": "Depois"},
        ]
        self.assertEqual(self.ler_linhas(self.executar(blocos, "--versiculos-entre", "3", "6")), [
            ["referencia", "inicio", "fim", "observacao"],
            *[["João 15:1–8", str(b["inicio"]), str(b["fim"]), b["observacao"]] for b in blocos[:4]],
        ])
        self.assertEqual(self.ler_linhas(self.executar(blocos[:1], "--versiculos-entre", "2", "3")), [
            ["referencia", "inicio", "fim", "observacao"],
        ])

    def test_faixa_invalida_ou_incompativel_nao_exporta(self):
        for opcoes in (("0", "2"), ("2", "9"), ("5", "3"), ("1", "2", "--versiculo", "2")):
            with self.subTest(opcoes=opcoes):
                processo = self.executar([], "--versiculos-entre", *opcoes)
                self.assertEqual(processo.returncode, 2)
                self.assertEqual(processo.stdout, b"")
                self.assertIn(b"--versiculos-entre", processo.stderr)
        invalido = self.executar([
            {"inicio": 1, "fim": 2, "observacao": "Dentro"},
            {"inicio": 7, "fim": 8, "observacao": " "},
        ], "--versiculos-entre", "1", "3")
        self.assertEqual(invalido.returncode, 2)
        self.assertEqual(invalido.stdout, b"")
        self.assertIn(b"Bloco 2:", invalido.stderr)
        outro_formato = subprocess.run(
            [sys.executable, str(ROOT / "app.py"), "-", "--csv", "--versiculos-entre", "1", "3"],
            input=b"{}", capture_output=True,
        )
        self.assertEqual(outro_formato.returncode, 2)
        self.assertEqual(outro_formato.stdout, b"")
        self.assertIn(b"--csv-observacoes", outro_formato.stderr)

    def test_exporta_indice_de_blocos_sem_incluir_observacoes(self):
        blocos = [
            {"inicio": 5, "fim": 8, "observacao": "Anotação privada fictícia A"},
            {"inicio": 1, "fim": 4, "observacao": "Anotação privada fictícia B"},
        ]
        indice = self.executar(blocos, "--sem-texto")
        self.assertEqual(self.ler_linhas(indice), [
            ["referencia", "inicio", "fim"],
            ["João 15:1–8", "5", "8"],
            ["João 15:1–8", "1", "4"],
        ])
        self.assertNotIn(b"privada", indice.stdout)
        self.assertEqual(self.ler_linhas(self.executar(blocos, "--sem-texto", "--versiculo", "2")), [
            ["referencia", "inicio", "fim"], ["João 15:1–8", "1", "4"],
        ])
        self.assertEqual(self.ler_linhas(self.executar([], "--sem-texto")), [
            ["referencia", "inicio", "fim"],
        ])
        invalid = self.executar(blocos + [{"inicio": 2, "fim": 3, "observacao": ""}], "--sem-texto")
        self.assertEqual(invalid.returncode, 2)
        self.assertEqual(invalid.stdout, b"")
        self.assertIn(b"Bloco 3:", invalid.stderr)

    def test_sem_texto_exige_csv_de_observacoes(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "app.py"), "-", "--sem-texto"],
            input=b"", capture_output=True, timeout=5,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"--sem-texto exige --csv-observacoes", result.stderr)
