'Organize uma passagem em blocos e identifique versículos ainda sem observação.'

import argparse
from collections import Counter
import os
import stat
import sys
from relatorio_csv import escrever_csv, escrever_observacoes_csv, escrever_sobreposicoes_csv
import json


def texto(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Use texto não vazio.")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as erro:
        raise ValueError("Use texto Unicode que possa ser exportado em UTF-8.") from erro
    return value.strip()


def inteiro(value, minimo=0):
    if type(value) is not int or value < minimo:
        raise ValueError(f"Use um número inteiro a partir de {minimo}.")
    return value


def agrupar_lacunas(versiculos):
    """Agrupa versículos ordenados e distintos em intervalos inclusivos."""
    intervalos = []
    for versiculo in versiculos:
        if intervalos and versiculo == intervalos[-1]["fim"] + 1:
            intervalos[-1]["fim"] = versiculo
        else:
            intervalos.append({"inicio": versiculo, "fim": versiculo})
    return intervalos


def run(data, *, incluir_diagnostico=False):
    if not isinstance(data, dict):
        raise ValueError("A entrada deve ser um objeto JSON.")
    if not isinstance(data["blocos"], list):
        raise ValueError("O campo blocos deve ser uma lista de objetos.")
    inicio, fim = inteiro(data["inicio"], 1), inteiro(data["fim"], 1)
    if fim < inicio or fim - inicio > 200:
        raise ValueError("Informe um intervalo crescente de até 201 versículos.")
    diagnostico = data.get("diagnostico", False)
    if type(diagnostico) is not bool:
        raise ValueError("diagnostico deve ser booleano.")

    contagens = Counter()
    for posicao, bloco in enumerate(data["blocos"], start=1):
        if not isinstance(bloco, dict):
            raise ValueError(f"Bloco {posicao}: deve ser um objeto.")
        try:
            primeiro, ultimo = inteiro(bloco["inicio"], 1), inteiro(bloco["fim"], 1)
            if not inicio <= primeiro <= ultimo <= fim:
                raise ValueError("intervalo fora da perícope ou em ordem inversa.")
            texto(bloco["observacao"])
        except KeyError as erro:
            raise ValueError(f"Bloco {posicao}: campo obrigatório ausente: {erro.args[0]}.") from erro
        except ValueError as erro:
            raise ValueError(f"Bloco {posicao}: {erro}") from erro
        contagens.update(range(primeiro, ultimo + 1))
    faltam = [versiculo for versiculo in range(inicio, fim + 1) if versiculo not in contagens]
    resultado = {
        "referencia": texto(data["referencia"]),
        "sem_observacao": faltam,
        "lacunas": agrupar_lacunas(faltam),
        "cobertura_percentual": round(100 * len(contagens) / (fim - inicio + 1), 1),
    }
    if diagnostico or incluir_diagnostico:
        anotados = sorted(contagens)
        resultado["versiculos_anotados"] = anotados
        resultado["sobreposicoes"] = [
            {"versiculo": versiculo, "observacoes": contagens[versiculo]}
            for versiculo in anotados if contagens[versiculo] > 1
        ]
    return resultado


def objeto_sem_campos_repetidos(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError("Campo JSON repetido.")
        objeto[chave] = valor
    return objeto


def rejeitar_constante_json(constante):
    raise ValueError(f"Constante numérica inválida em JSON: {constante}.")


MAX_JSON_BYTES = 1_000_000
VERSION = "0.1.0"


def ler_entrada(entrada):
    """Limit reads and reject special paths without waiting for a FIFO writer."""
    if entrada == "-":
        return sys.stdin.buffer.read(MAX_JSON_BYTES + 1)
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    try:
        # Validate before opening devices and again on the descriptor to cover
        # replacements between the initial check and open.
        if not stat.S_ISREG(os.stat(entrada).st_mode):
            raise ValueError("A entrada por caminho deve ser um arquivo regular.")
        descriptor = os.open(entrada, flags)
        try:
            if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                raise ValueError("A entrada por caminho deve ser um arquivo regular.")
            with os.fdopen(descriptor, "rb", closefd=False) as source:
                return source.read(MAX_JSON_BYTES + 1)
        finally:
            os.close(descriptor)
    except OSError:
        raise ValueError("Não foi possível ler o arquivo JSON local.") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("entrada", help="Arquivo JSON com os dados ou - para a entrada padrão")
    saida = parser.add_mutually_exclusive_group()
    saida.add_argument("--validar", action="store_true", help="Validar a entrada sem emitir relatório")
    saida.add_argument("--resumo", action="store_true", help="Mostrar apenas totais e porcentagem de cobertura em JSON")
    saida.add_argument("--diagnostico", action="store_true", help="Incluir sobreposições no relatório JSON sem editar a entrada")
    saida.add_argument("--csv", action="store_true", help="Exportar os intervalos de versículos sem observação em CSV")
    saida.add_argument("--csv-sobreposicoes", action="store_true", help="Exportar versículos com observação em mais de um bloco")
    saida.add_argument("--csv-observacoes", action="store_true", help="Exportar os blocos e suas observações em CSV")
    filtro = parser.add_mutually_exclusive_group()
    filtro.add_argument("--versiculo", type=int, metavar="N",
                        help="No CSV de observações, listar apenas blocos que contêm o versículo N")
    filtro.add_argument("--versiculos-entre", type=int, nargs=2, metavar=("INÍCIO", "FIM"),
                        help="No CSV de observações, listar blocos que intersectam uma faixa inclusiva")
    parser.add_argument("--sem-texto", action="store_true",
                        help="No CSV de observações, exportar apenas referência e limites dos blocos")
    parser.add_argument("--falhar-se-incompleta", action="store_true",
                        help="Manter o relatório JSON e sair com código 1 se houver lacunas")
    parser.add_argument("--falhar-se-sobreposta", action="store_true",
                        help="Manter o relatório JSON e sair com código 1 se blocos se sobrepõem")
    parser.add_argument("--com-qualidade", action="store_true",
                        help="No resumo, contar intervalos sem observação e versículos sobrepostos")
    args = parser.parse_args()
    if args.com_qualidade and not args.resumo:
        parser.error("--com-qualidade exige --resumo.")
    if args.validar and (args.falhar_se_incompleta or args.falhar_se_sobreposta):
        parser.error("--validar não combina com opções de falha por qualidade do relatório.")
    if args.falhar_se_incompleta and (args.csv or args.csv_observacoes or args.csv_sobreposicoes):
        parser.error("--falhar-se-incompleta requer saída JSON.")
    if args.falhar_se_sobreposta and (args.csv or args.csv_observacoes or args.csv_sobreposicoes):
        parser.error("--falhar-se-sobreposta requer saída JSON.")
    if args.sem_texto and not args.csv_observacoes:
        parser.error("--sem-texto exige --csv-observacoes.")
    if args.versiculo is not None and not args.csv_observacoes:
        parser.error("--versiculo exige --csv-observacoes.")
    if args.versiculos_entre is not None and not args.csv_observacoes:
        parser.error("--versiculos-entre exige --csv-observacoes.")

    try:
        raw = ler_entrada(args.entrada)
        if len(raw) > MAX_JSON_BYTES:
            raise ValueError("JSON excede o limite de 1 MB.")
        data = json.loads(
            raw.decode("utf-8-sig"),
                object_pairs_hook=objeto_sem_campos_repetidos,
                parse_constant=rejeitar_constante_json,
            )
        if not isinstance(data, dict):
            raise ValueError("A entrada deve ser um objeto JSON.")
        diagnostico = args.diagnostico or args.csv_sobreposicoes or data.get("diagnostico", False)
        result = run(data, incluir_diagnostico=(
            diagnostico or args.falhar_se_sobreposta or args.com_qualidade
        ))
        sobrepostos = len(result.get("sobreposicoes", ()))
        if (args.falhar_se_sobreposta or args.com_qualidade) and not diagnostico:
            result.pop("sobreposicoes")
            result.pop("versiculos_anotados")
        if args.versiculo is not None and not data["inicio"] <= args.versiculo <= data["fim"]:
            raise ValueError("O versículo selecionado está fora da perícope.")
        if args.versiculos_entre is not None:
            primeiro, ultimo = args.versiculos_entre
            if not data["inicio"] <= primeiro <= ultimo <= data["fim"]:
                raise ValueError("--versiculos-entre exige uma faixa em ordem e dentro da perícope.")
    except RecursionError:
        parser.exit(2, "O JSON tem níveis de aninhamento demais.\n")
    except (KeyError, TypeError, ValueError, UnicodeError, OSError) as exc:
        parser.exit(2, f"Erro nos dados ou na execução: {exc}\n")

    if args.validar:
        return 0

    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if args.csv:
        escrever_csv(result, sys.stdout)
    elif args.csv_sobreposicoes:
        escrever_sobreposicoes_csv(result, sys.stdout)
    elif args.csv_observacoes:
        blocos = data["blocos"]
        if args.versiculo is not None:
            blocos = (bloco for bloco in blocos if bloco["inicio"] <= args.versiculo <= bloco["fim"])
        elif args.versiculos_entre is not None:
            primeiro, ultimo = args.versiculos_entre
            blocos = (bloco for bloco in blocos if bloco["inicio"] <= ultimo and bloco["fim"] >= primeiro)
        escrever_observacoes_csv(result["referencia"], blocos, sys.stdout, incluir_texto=not args.sem_texto)
    else:
        relatorio = result
        if args.resumo:
            total = data["fim"] - data["inicio"] + 1
            faltantes = len(result["sem_observacao"])
            relatorio = {
                "total_versiculos": total,
                "anotados": total - faltantes,
                "faltantes": faltantes,
                "cobertura_percentual": result["cobertura_percentual"],
            }
            if args.com_qualidade:
                relatorio["intervalos_sem_observacao"] = len(result["lacunas"])
                relatorio["versiculos_sobrepostos"] = sobrepostos
        print(json.dumps(relatorio, ensure_ascii=False, indent=2, allow_nan=False))
        if args.falhar_se_incompleta and result["sem_observacao"]:
            return 1
        if args.falhar_se_sobreposta and sobrepostos:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
