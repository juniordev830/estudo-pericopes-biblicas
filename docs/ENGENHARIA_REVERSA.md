# Engenharia reversa e estudo — Estudo de perícopes bíblicas

## Objetivo e fluxo

Mapeamento de blocos do texto e lacunas de observação. Em app.py, siga run até agrupar_lacunas e compare o intervalo encontrado com a entrada de exemplo. relatorio_csv.py converte o resultado para tabela.

**Tecnologias identificadas** · Python.

**Revisão de referência** · `a23a0b3cba14`.

```mermaid
flowchart TD
    Input["Arquivo JSON regular ou stdin"] --> CLI["app.py · ler_entrada e main"]
    CLI --> Rules["app.py · run"]
    Rules --> Standard["Resultado da análise"]
    Standard --> CSV["relatorio_csv.py"]
```

## Mapa do código

| Caminho | Papel de leitura | Símbolos selecionados |
| --- | --- | --- |
| [app.py](../app.py) | Ponto de leitura para entrada ou composição | `ler_entrada`, `texto`, `inteiro`, `agrupar_lacunas`, `run`, `objeto_sem_campos_repetidos`, `rejeitar_constante_json`, `main` |
| [relatorio_csv.py](../relatorio_csv.py) | Implementação | `celula`, `linhas`, `escrever_csv` |

## Roteiro de estudo e desenvolvimento

1. Comece pelo fluxo descrito acima e localize seus pontos de entrada no mapa. Acompanhe uma entrada válida até a transformação ou a resposta.
2. Abra um teste relacionado ao fluxo e descreva qual regra ele protege. Compare o tratamento esperado para entradas válidas, inválidas e nos limites.
3. Ao adicionar uma regra, determine qual módulo controla o dado e cubra o caso nesse nível. Em seguida, confira o efeito no comando, na API ou na interface de entrada.

**Pergunta de entrevista**

Como tratar lacunas adjacentes sem emitir intervalos sobrepostos?

## Testes versionados

Arquivos para começar a leitura dos cenários de teste: [test_app.py](../test_app.py), [test_json_size_limit.py](../test_json_size_limit.py), [test_lacunas.py](../test_lacunas.py), [test_saida_csv.py](../test_saida_csv.py), [test_stdin.py](../test_stdin.py), [test_validation.py](../test_validation.py).

Os comandos e versões de runtime usados no CI ficam em [.github/workflows/testes.yml](../.github/workflows/testes.yml).

[Voltar ao README](../README.md).
