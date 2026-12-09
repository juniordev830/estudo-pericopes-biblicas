# Texto que pode ser exportado em UTF-8

- A referência e as observações precisam ser texto Unicode válido, inclusive
  quando vierem em escapes JSON. Um substituto isolado é recusado antes de
  escrever qualquer relatório, com diagnóstico de entrada e código 2.
- O diagnóstico de uma observação inválida identifica o bloco. Pares JSON
  válidos, acentos e caracteres suplementares continuam nos relatórios.
- Entrada de arquivo e stdin mantêm os limites anteriores. Nenhum relatório
  válido muda de formato.
