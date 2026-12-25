# Estudo de perícopes bíblicas

**Navegação** · [Rodar](#rodar) · [Uso](#uso) · [Fontes e exemplos](#fontes-e-exemplos) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Versão local 0.1.0. Organize uma passagem em blocos e identifique versículos ainda sem observação.

## Rodar

Na raiz do repositório, use Python 3.10 ou mais recente. Não é preciso instalar pacotes. Por padrão, o programa lê um arquivo JSON local e imprime o relatório em JSON.

```bash
python app.py exemplo.json
python -m unittest discover -v
```

### Do primeiro diagnóstico à cobertura completa

Copie `exemplo.json` para `meu-estudo.json`. Na cópia, os blocos cobrem
os versículos 1 a 3 e 5 a 8 de João 15. Consulte o progresso:

```bash
python app.py meu-estudo.json --resumo --falhar-se-incompleta
```

A saída informa 7 de 8 versículos anotados (87,5%), e o comando termina
com código 1. Leia João 15:4 e acrescente à lista `blocos` um objeto com
`inicio` e `fim` iguais a 4 e sua anotação no campo `observacao`. No
segundo diagnóstico, a saída indica 8 de 8 (100%) e código 0. Isso confirma
apenas que não há lacunas na anotação, não que a interpretação esteja correta.

Para começar outra perícope, altere na cópia a `referencia`, o `inicio` e o
`fim` gerais. Represente cada trecho anotado com os mesmos três campos de
bloco, respeitando os limites da passagem. Salve o JSON em UTF-8. O programa
lê o arquivo, mas não o modifica.

Use `--falhar-se-sobreposta` em revisões que exigem blocos sem
sobreposição. Por exemplo, `python app.py exemplo.json --diagnostico --falhar-se-sobreposta`
mantém o diagnóstico JSON e retorna código 1 se um versículo estiver em
mais de um bloco. Sobreposições podem ser intencionais, então a opção não
muda o comportamento padrão. Pode ser combinada com
`--falhar-se-incompleta`: basta uma das condições para retornar 1. A opção
também funciona com `--resumo`, sem incluir detalhes extras na saída.

## Uso

Informe a referência, o primeiro e último versículo da perícope e os blocos já observados. Os intervalos são inclusivos. O relatório devolve os versículos sem observação em `sem_observacao`, as lacunas contíguas em `lacunas` e a cobertura percentual. Cada lacuna usa `inicio` e `fim` inclusivos; quando não há lacunas, a lista é vazia. Os blocos sobrepostos são contados uma única vez.

Exemplo de saída para `exemplo.json`:

```json
{
  "referencia": "João 15:1–8",
  "sem_observacao": [4],
  "lacunas": [{"inicio": 4, "fim": 4}],
  "cobertura_percentual": 87.5
}
```

Se um bloco estiver inválido, a linha de comando indica sua posição na lista
e o nome do campo quando ele estiver ausente. As observações não são exibidas
no erro.

## Resumo para compartilhar

Para compartilhar só a quantidade de versículos anotados e faltantes,
o total da perícope e a porcentagem de cobertura, use:

```bash
python app.py exemplo.json --resumo
```

O resumo JSON omite a referência, as posições dos versículos e o texto das
anotações. Todos os blocos são validados e sobreposições contam apenas uma
vez. Use `--resumo` no lugar do diagnóstico detalhado ou da exportação CSV.

Para compartilhar também indicadores de revisão sem revelar a passagem nem
as observações, use `python app.py exemplo.json --resumo --com-qualidade`.
Além dos totais habituais, o JSON inclui `intervalos_sem_observacao` (uma
lacuna contínua conta uma vez) e `versiculos_sobrepostos` (cada versículo em
dois ou mais blocos conta uma vez). Sem essa opção, o formato do resumo
permanece igual. Os critérios de falha continuam funcionando com o resumo.

Para usar a cobertura em uma automação, rode
`python app.py exemplo.json --falhar-se-incompleta`. O relatório JSON continua
disponível: o código é 0 quando todos os versículos têm observação, 1 quando
restam lacunas e 2 quando a entrada ou as opções são inválidas. A opção combina
com `--diagnostico` ou `--resumo`, mas não com CSV. Ela verifica a presença de observações,
não a sua qualidade.

## Fontes e exemplos

Os exemplos incluem referências bíblicas, perguntas e anotações de demonstração. Consulte o texto e o contexto em uma [tradução publicada pela Sociedade Bíblica do Brasil](https://www.sbb.org.br/traducoes-da-biblia). Para aprofundar, o catálogo da [Nova Bíblia de Estudo Almeida](https://www.sbb.org.br/nova-almeida/biblias-de-estudo/biblia-de-estudo-almeida) e o do [Comentário Bíblico Pentecostal do Novo Testamento, CPAD](https://www.cpad.com.br/comentario-biblico-pentecostal-novo-testamento-/p) ajudam a identificar edições. Registre as páginas verificadas na sua própria consulta.

## Exportação para planilha

Use `python app.py exemplo.json --csv > relatorio.csv` para exportar os intervalos de versículos sem observação. O CSV usa ponto e vírgula, conserva a ordem do relatório e inclui o cabeçalho mesmo quando a seleção está vazia. O JSON continua sendo a saída padrão.

Para preparar um roteiro de aula a partir dos blocos já anotados, use
`python app.py exemplo.json --csv-observacoes > observacoes.csv`.
Cada linha reúne a referência, o início e fim inclusivos e o texto da observação.
A exportação mantém a ordem do JSON e não une blocos sobrepostos, para manter as
anotações separadas. Sem blocos, o arquivo contém apenas o cabeçalho. O arquivo
inclui suas anotações: revise o conteúdo antes de compartilhá-lo.

Para compartilhar apenas o esquema de blocos sem o texto das anotações, use
`python app.py exemplo.json --csv-observacoes --sem-texto`. O CSV contém só
referência, início e fim, na ordem do roteiro. A opção pode ser usada junto
com os filtros por versículo ou faixa; a validação do roteiro continua igual.

Acrescente `--versiculo 5` ao comando de exportação de observações para
listar apenas os blocos que incluem o versículo 5. Os intervalos originais e
a ordem dos blocos são preservados. Se não houver correspondências, sai só
o cabeçalho; um versículo fora da perícope é rejeitado.

Para preparar apenas um trecho da aula, use `--versiculos-entre INÍCIO FIM`
no lugar de `--versiculo`. Por exemplo, `--csv-observacoes --versiculos-entre 3 6`
inclui todo bloco que contenha ao menos um versículo de 3 a 6, incluindo os
extremos. O texto, os intervalos originais e a ordem dos blocos não mudam.
A faixa deve estar em ordem e dentro da perícope; todos os blocos são validados
antes da exportação, inclusive os que ficarem de fora.

Também é possível encadear a ferramenta com outro comando usando `-` como entrada. Exemplo em um terminal Bash:

```bash
cat exemplo.json | python app.py -
```

## Diagnóstico opcional de sobreposição

Adicione `"diagnostico": true` ao objeto JSON para listar os
`versiculos_anotados` e as `sobreposicoes` (versículos com observações em
mais de um bloco). Cada bloco válido conta uma vez para cada versículo
em seu intervalo. Por exemplo, os blocos de 5 a 7 e de 7 a 8 produzem a
sobreposição `{"versiculo": 7, "observacoes": 2}`.

Para gerar o relatório JSON detalhado sem editar o arquivo de entrada, use
`python app.py exemplo.json --diagnostico`. A opção funciona também com
`-` e vale para esta execução, inclusive se o campo no JSON estiver como
`false`. Escolha o JSON detalhado ou uma das opções CSV, sem combiná-las.

O diagnóstico não altera lacunas nem cobertura: cada versículo anotado
continua contando uma única vez na porcentagem. Sem o campo (ou com
`false`), a saída JSON permanece igual quando nenhuma opção é passada. A opção `--csv` continua exportando
somente as lacunas. Para analisar as sobreposições numa planilha, use
`python app.py exemplo.json --csv-sobreposicoes > sobreposicoes.csv`.
Cada linha traz a referência, o versículo e o número de observações.
Veja o [contrato da exportação](docs/specs/csv-sobreposicoes.md).

## Arquitetura

```mermaid
flowchart TD
    subgraph INPUT["Entrada local"]
        arquivo("Estudo de exemplo<br/>exemplo.json")
        pipe("JSON pela entrada padrão<br/>app.py · argumento -")
    end
    subgraph CLI["Interface de terminal"]
        leitor("Leitura limitada de arquivo regular ou stdin<br/>app.py · ler_entrada e main")
    end
    subgraph DOMAIN["Regras de cobertura"]
        analise("Valida blocos e mede a cobertura<br/>app.py · run")
        lacunas("Agrupa versículos sem anotação<br/>app.py · agrupar_lacunas")
    end
    subgraph OUTPUT["Saídas locais"]
        json("Relatório ou totais em JSON<br/>app.py · stdout")
        csv("Exportação para planilha<br/>relatorio_csv.py")
        valida("Validação sem emitir estudo<br/>app.py · --validar")
    end
    arquivo -->|"lê até 1 MB"| leitor
    pipe -.->|"alternativa ao arquivo"| leitor
    leitor -->|"entrega o estudo decodificado"| analise
    analise -->|"converte lacunas em intervalos"| lacunas
    analise -->|"fornece cobertura e diagnóstico"| json
    analise -.->|"fornece dados para exportar"| csv
    analise -.->|"confirma os blocos sem relatório"| valida

    classDef entrada fill:#dcecfb,stroke:#587b9a,color:#172c42
    classDef cli fill:#ddf2e6,stroke:#498467,color:#193b2c
    classDef dominio fill:#fbe8d7,stroke:#a07146,color:#462d1a
    classDef saida fill:#f7dfe8,stroke:#9b6280,color:#43243a
    class arquivo,pipe entrada
    class leitor cli
    class analise,lacunas dominio
    class json,csv,valida saida
    style INPUT fill:#f0f7fd,stroke:#587b9a,color:#172c42,rx:12,ry:12
    style CLI fill:#eff8f2,stroke:#498467,color:#193b2c,rx:12,ry:12
    style DOMAIN fill:#fff4e8,stroke:#a07146,color:#462d1a,rx:12,ry:12
    style OUTPUT fill:#fdf1f5,stroke:#9b6280,color:#43243a,rx:12,ry:12
```

O [programa principal](app.py) lê o [JSON de exemplo](exemplo.json) ou a entrada
padrão e só emite a saída depois de validar os blocos. A [exportação CSV](relatorio_csv.py)
recebe os dados do comando e os escreve no terminal; o arquivo de origem não é alterado.

## Código e roteiro de estudo

Como tratar lacunas adjacentes sem emitir intervalos sobrepostos? O [guia de engenharia reversa](docs/ENGENHARIA_REVERSA.md) reúne o mapa dos módulos e uma pergunta técnica baseada no projeto.

## Validar sem compartilhar o estudo

Na raiz do projeto, execute `python app.py exemplo.json --validar`.
O comando verifica o JSON e seus blocos com as mesmas regras do relatório,
sem imprimir o estudo nem modificar o arquivo. Uma entrada válida termina
sem saída (código 0); uma entrada inválida retorna código 2 e escreve um
diagnóstico em stderr. Trate esse diagnóstico como privado para arquivos
reais. Uma lacuna de cobertura não invalida o arquivo: para exigir cobertura
completa ou ausência de sobreposições, use as opções de relatório correspondentes.

## Privacidade e distribuição local

A leitura por caminho aceita somente arquivos regulares (incluindo links
explícitos para arquivos regulares); pipes nomeados e dispositivos não são
aceitos. A entrada padrão continua suportada. O limite é de 1.000.000 bytes.
Erros de abertura e de campos JSON repetidos não expõem caminhos nem
nomes de campos desconhecidos. O programa não grava sua entrada nem envia
dados pela rede. O terminal e os arquivos para os quais você redirecionar
a saída permanecem sob seu controle. Relatórios detalhados podem conter
informações privadas; prefira o resumo ao compartilhar.

```bash
python app.py --version
python tools/package_release.py estudo-pericopes-0.1.0.zip
```

O ZIP de fontes contém apenas código, testes, documentação, exemplo já
versionado e manifesto SHA-256. O script não sobrescreve um arquivo
existente. A suíte verifica duas construções byte a byte e executa a CLI
extraída; para reconstruir de forma reproduzível use a mesma revisão.
Não é necessário instalar dependências de execução. Para retornar à versão
anterior, mantenha o ZIP validado daquela revisão e execute-o em uma pasta
separada. O projeto não declara licença autoral; o pacote é para validação
privada e não autoriza redistribuição. O exemplo contém somente referências
e observações ilustrativas, não incorpora textos bíblicos ou comentários
de editoras. Os links externos não fazem parte do pacote. Verifique seus
direitos sobre qualquer conteúdo que incluir nas próprias anotações.

Mantido por [João Junior](https://github.com/juniordev830).
