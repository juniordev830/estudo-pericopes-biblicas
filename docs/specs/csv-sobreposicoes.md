# Exportar sobreposições em CSV
- `--csv-sobreposicoes` gera uma linha por versículo coberto por mais de um bloco.
- A ordem é crescente; sem sobreposição, gera só o cabeçalho.
- O JSON e o CSV de lacunas mantêm os formatos anteriores. Os dois CSVs são opções exclusivas.
- O modo calcula o diagnóstico mesmo com `diagnostico: false`, sem modificar os dados.
