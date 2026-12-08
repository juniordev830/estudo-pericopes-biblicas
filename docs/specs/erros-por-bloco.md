# Localizar erros de preenchimento em um bloco

Quando um bloco individual estiver inválido, indicar no erro sua posição na lista, começando em 1. Campos obrigatórios ausentes indicam também o nome do campo. Não exibir o conteúdo das observações no erro.

A CLI continua retornando código 2 e nenhuma saída parcial para dados inválidos, tanto por arquivo quanto por entrada padrão. Uma coleção que não é lista mantém o erro da coleção inteira. Os relatórios válidos (JSON, CSV e diagnóstico) não mudam.
