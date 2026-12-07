import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")
BASE = {
    "referencia": "João 15:5–10",
    "inicio": 5,
    "fim": 10,
    "blocos": [
        {"inicio": 7, "fim": 8, "observacao": "Observe a sequência."},
        {"inicio": 5, "fim": 7, "observacao": "Leia no contexto."},
        {"inicio": 6, "fim": 7, "observacao": "Compare os pontos."},
    ],
}


def cli(dados, *args):
    return subprocess.run(
        [sys.executable, str(APP), "-", *args],
        input=json.dumps(dados, ensure_ascii=False).encode("utf-8"),
        capture_output=True,
        timeout=10,
    )


class DiagnosticoCliTest(unittest.TestCase):
    def test_separa_cobertura_unica_da_contagem_de_observacoes(self):
        antigo = cli(BASE)
        self.assertEqual(antigo.returncode, 0, antigo.stderr)
        relatorio_original = json.loads(antigo.stdout)
        self.assertEqual(
            relatorio_original,
            {
                "referencia": "João 15:5–10",
                "sem_observacao": [9, 10],
                "lacunas": [{"inicio": 9, "fim": 10}],
                "cobertura_percentual": 66.7,
            },
        )

        resultado = cli({**BASE, "diagnostico": True})
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        relatorio = json.loads(resultado.stdout)
        self.assertEqual(relatorio.pop("versiculos_anotados"), [5, 6, 7, 8])
        self.assertEqual(
            relatorio.pop("sobreposicoes"),
            [{"versiculo": 6, "observacoes": 2}, {"versiculo": 7, "observacoes": 3}],
        )
        self.assertEqual(relatorio, relatorio_original)

    def test_opcao_cli_equivale_ao_campo_json_sem_alterar_a_entrada(self):
        esperado = cli({**BASE, "diagnostico": True})
        self.assertEqual(esperado.returncode, 0, esperado.stderr)
        for dados in (BASE, {**BASE, "diagnostico": False}):
            with self.subTest(dados=dados):
                resultado = cli(dados, "--diagnostico")
                self.assertEqual(resultado.returncode, 0, resultado.stderr)
                self.assertEqual(resultado.stdout, esperado.stdout)

    def test_opcao_cli_nao_ignora_tipo_invalido_nem_combina_formatos(self):
        invalido = cli({**BASE, "diagnostico": "sim"}, "--diagnostico")
        self.assertEqual(invalido.returncode, 2)
        self.assertIn(b"diagnostico deve ser booleano", invalido.stderr)
        self.assertEqual(invalido.stdout, b"")
        for formato in ("--csv", "--csv-sobreposicoes"):
            with self.subTest(formato=formato):
                resultado = cli(BASE, "--diagnostico", formato)
                self.assertEqual(resultado.returncode, 2)
                self.assertIn(b"not allowed with argument", resultado.stderr)
                self.assertEqual(resultado.stdout, b"")

    def test_sem_blocos_nao_inventa_versiculos_anotados(self):
        resultado = cli({**BASE, "blocos": [], "diagnostico": True})
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        relatorio = json.loads(resultado.stdout)
        self.assertEqual(relatorio["versiculos_anotados"], [])
        self.assertEqual(relatorio["sobreposicoes"], [])
        self.assertEqual(relatorio["cobertura_percentual"], 0.0)
        self.assertEqual(relatorio["sem_observacao"], list(range(5, 11)))

    def test_csv_e_json_padrao_permanecem_com_as_mesmas_colunas_e_dados(self):
        for args in [(), ("--csv",)]:
            with self.subTest(args=args):
                padrao = cli(BASE, *args)
                sem_diagnostico = cli({**BASE, "diagnostico": False}, *args)
                self.assertEqual(padrao.returncode, 0, padrao.stderr)
                self.assertEqual(sem_diagnostico.returncode, 0, sem_diagnostico.stderr)
                self.assertEqual(padrao.stdout, sem_diagnostico.stdout)
        csv = cli({**BASE, "diagnostico": True}, "--csv")
        self.assertEqual(csv.returncode, 0, csv.stderr)
        self.assertEqual(csv.stdout, cli(BASE, "--csv").stdout)

    def test_rejeita_opcao_nao_booleana_e_observacao_em_branco(self):
        for valor in (1, "sim", None):
            with self.subTest(valor=valor):
                resultado = cli({**BASE, "diagnostico": valor})
                self.assertEqual(resultado.returncode, 2)
                self.assertEqual(resultado.stdout, b"")
                self.assertIn(b"diagnostico", resultado.stderr)
        resultado = cli({
            **BASE,
            "blocos": [{**BASE["blocos"][0], "observacao": "  "}],
            "diagnostico": True,
        })
        self.assertEqual(resultado.returncode, 2)
        self.assertEqual(resultado.stdout, b"")
        self.assertIn(b"texto", resultado.stderr)


class SobreposicoesCsvTest(unittest.TestCase):
    def test_exporta_as_mesmas_contagens_do_diagnostico_em_ordem(self):
        import csv

        resultado = cli({**BASE, "diagnostico": False}, "--csv-sobreposicoes")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        linhas = list(csv.DictReader(resultado.stdout.decode("utf-8").splitlines(), delimiter=";"))
        self.assertEqual(linhas, [
            {"referencia": BASE["referencia"], "versiculo": "6", "observacoes": "2"},
            {"referencia": BASE["referencia"], "versiculo": "7", "observacoes": "3"},
        ])
        self.assertEqual(resultado.stdout, cli({**BASE, "diagnostico": True}, "--csv-sobreposicoes").stdout)

    def test_sem_sobreposicoes_exporta_apenas_cabecalho(self):
        resultado = cli({**BASE, "blocos": BASE["blocos"][:1]}, "--csv-sobreposicoes")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stdout, b'"referencia";"versiculo";"observacoes"\n')

    def test_nao_combina_os_formatos_csv(self):
        resultado = cli(BASE, "--csv", "--csv-sobreposicoes")
        self.assertEqual(resultado.returncode, 2)
        self.assertIn(b"not allowed with argument", resultado.stderr)
        self.assertEqual(resultado.stdout, b"")

    def test_nao_exporta_dados_invalidos(self):
        resultado = cli({**BASE, "diagnostico": "sim"}, "--csv-sobreposicoes")
        self.assertEqual(resultado.returncode, 2)
        self.assertIn(b"diagnostico deve ser booleano", resultado.stderr)
        self.assertEqual(resultado.stdout, b"")
