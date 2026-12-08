import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


APP = Path(__file__).with_name("app.py")
BLOCO = {"inicio": 1, "fim": 2, "observacao": "Anotação inteiramente fictícia A"}
OBSERVACAO = "Anotação fictícia que não deve aparecer no erro"


class ErrosBlocosCliTest(unittest.TestCase):
    def test_erro_indica_a_posicao_e_nao_exibe_observacoes(self):
        for bloco, detalhe in [
            (None, "deve ser um objeto."),
            ({"inicio": 2, "fim": 3}, "campo obrigatório ausente: observacao."),
            ({"inicio": 2, "fim": 3, "observacao": ""}, "Use texto não vazio."),
            ({"inicio": True, "fim": 3, "observacao": OBSERVACAO},
             "Use um número inteiro"),
            ({"inicio": 3, "fim": 6, "observacao": OBSERVACAO},
             "intervalo fora da perícope"),
        ]:
            with self.subTest(detalhe=detalhe):
                payload = json.dumps({
                    "referencia": "Marcador inventado",
                    "inicio": 1, "fim": 5, "blocos": [BLOCO, bloco],
                })
                result = subprocess.run([sys.executable, str(APP), "-", "--csv"],
                                        input=payload, capture_output=True, encoding="utf-8", timeout=10)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("Bloco 2: " + detalhe, result.stderr)
                self.assertNotIn(OBSERVACAO, result.stderr)
                self.assertNotIn(BLOCO["observacao"], result.stderr)

    def test_erro_por_arquivo_nao_altera_entrada(self):
        payload = json.dumps({
            "referencia": "Marcador inventado", "inicio": 1, "fim": 5,
            "blocos": [BLOCO, BLOCO, {"inicio": 4, "observacao": OBSERVACAO}],
        }).encode("utf-8")
        with TemporaryDirectory() as temporary:
            source = Path(temporary) / "ficticio.json"
            source.write_bytes(payload)
            result = subprocess.run([sys.executable, str(APP), str(source)],
                                    capture_output=True, encoding="utf-8", timeout=10)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertIn("Bloco 3: campo obrigatório ausente: fim.", result.stderr)
            self.assertNotIn(OBSERVACAO, result.stderr)
            self.assertEqual(source.read_bytes(), payload)
