import csv


def celula(valor):
    """Mantém texto com aparência de fórmula como texto em planilhas."""
    if not isinstance(valor, str):
        return valor
    prefixos = ("=", "+", "-", "@", "＝", "＋", "－", "＠")
    if valor.lstrip().startswith(prefixos) or valor.startswith(("\t", "\r", "\n")):
        return "'" + valor
    return valor


def linhas(relatorio):
    for lacuna in relatorio["lacunas"]:
        inicio, fim = lacuna["inicio"], lacuna["fim"]
        yield relatorio["referencia"], inicio, fim, fim - inicio + 1


def escrever_linhas(cabecalho, registros, destino):
    escritor = csv.writer(destino, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\n")
    escritor.writerow(cabecalho)
    for linha in registros:
        escritor.writerow([celula(valor) for valor in linha])


def escrever_csv(relatorio, destino):
    escrever_linhas(("referencia", "inicio", "fim", "versiculos"), linhas(relatorio), destino)


def escrever_sobreposicoes_csv(relatorio, destino):
    registros = (
        (relatorio["referencia"], item["versiculo"], item["observacoes"])
        for item in relatorio["sobreposicoes"]
    )
    escrever_linhas(("referencia", "versiculo", "observacoes"), registros, destino)


def escrever_observacoes_csv(referencia, blocos, destino, *, incluir_texto=True):
    cabecalho = ("referencia", "inicio", "fim")
    if incluir_texto:
        cabecalho += ("observacao",)
    registros = (
        (referencia, bloco["inicio"], bloco["fim"]) +
        ((bloco["observacao"],) if incluir_texto else ())
        for bloco in blocos
    )
    escrever_linhas(cabecalho, registros, destino)
