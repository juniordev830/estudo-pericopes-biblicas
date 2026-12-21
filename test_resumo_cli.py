import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")


class ResumoCliTest(unittest.TestCase):
    def executar(self, blocos, *opcoes):
        entrada = {"referencia": "Estudo privado", "inicio": 1, "fim": 5,
                   "blocos": blocos, "diagnostico": True}
        return subprocess.run([sys.executable, str(APP), "-", "--resumo", *opcoes],
                              input=json.dumps(entrada), text=True, capture_output=True,
                              timeout=10)

    def test_totais_apenas_com_sobreposicao_e_lacuna(self):
        blocos = [{"inicio": 1, "fim": 2, "observacao": "Privada"},
                  {"inicio": 2, "fim": 3, "observacao": "Outra"}]
        r = self.executar(blocos, "--falhar-se-incompleta")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(json.loads(r.stdout), {
            "total_versiculos": 5, "anotados": 3, "faltantes": 2,
            "cobertura_percentual": 60.0,
        })

    def test_totais_de_qualidade_sem_expor_posicoes_ou_texto(self):
        blocos = [{"inicio": 1, "fim": 3, "observacao": "Privada"},
                  {"inicio": 2, "fim": 3, "observacao": "Outra"},
                  {"inicio": 2, "fim": 2, "observacao": "Terceira"}]
        r = self.executar(blocos, "--com-qualidade", "--falhar-se-sobreposta")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(json.loads(r.stdout), {
            "total_versiculos": 5, "anotados": 3, "faltantes": 2,
            "cobertura_percentual": 60.0, "intervalos_sem_observacao": 1,
            "versiculos_sobrepostos": 2,
        })

    def test_totais_de_qualidade_sem_sobreposicao(self):
        r = self.executar([], "--com-qualidade")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["versiculos_sobrepostos"], 0)

    def test_totais_de_qualidade_exigem_resumo(self):
        r = subprocess.run([sys.executable, str(APP), "-", "--com-qualidade"],
                           input="{}", text=True, capture_output=True, timeout=10)
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("--com-qualidade exige --resumo", r.stderr)

    def test_rejeita_dados_invalidos_e_formatos_incompativeis(self):
        for blocos, opcoes in (([{"inicio": 1}], ()), ([], ("--csv",)),
                              ([], ("--diagnostico",))):
            with self.subTest(blocos=blocos, opcoes=opcoes):
                r = self.executar(blocos, *opcoes)
                self.assertEqual((r.returncode, r.stdout), (2, ""))
        valido = self.executar([{"inicio": 1, "fim": 5, "observacao": "Completa"}],
                               "--falhar-se-incompleta")
        self.assertEqual(valido.returncode, 0, valido.stderr)
        self.assertEqual(json.loads(valido.stdout)["faltantes"], 0)
