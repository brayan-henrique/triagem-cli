# SPEC — Triagem CLI (v0.1)

## 1. Objetivo
Ferramenta de linha de comando (CLI) em Python que recebe uma frase solta em linguagem natural, envia para uma API de IA usando Structured Outputs e salva uma tarefa estruturada e validada em um arquivo JSON local (`tarefas.json`).

## 2. Comandos da CLI
O programa deve suportar exatamente 3 subcomandos via `argparse`:

1. `add "<texto>"`
   - Envia `<texto>` para a IA e recebe um objeto tipado (`TarefaExtraida`) contendo:
     - `titulo`: string curta e clara (3 a 60 caracteres)
     - `categoria`: exatamente uma entre `"estudo" | "trabalho" | "pessoal" | "projeto" | "outro"`
     - `prioridade`: exatamente uma entre `"baixa" | "media" | "alta"`
     - `prazo`: string opcional no formato `YYYY-MM-DD` (ou `null` se não houver data na frase)
     - `proxima_acao`: passo concreto inicial (ex.: "Abrir capítulo 2 de cinemática")
   - Gera um `id` numérico sequencial, marca `concluida = false`, salva em `tarefas.json` e imprime um resumo limpo no terminal.

2. `list`
   - Lê `tarefas.json` e exibe todas as tarefas ordenadas por prioridade (`alta` > `media` > `baixa`), mostrando `[ ]` para pendentes e `[x]` para concluídas.
   - Se não houver tarefas, exibe: `"Nenhuma tarefa cadastrada."`

3. `done <id>`
   - Marca a tarefa com o `<id>` informado como `concluida = true` e salva em `tarefas.json`.
   - Se o `<id>` não existir, exibe uma mensagem de erro amigável sem quebrar com traceback.

## 3. Casos de Borda (Obrigatório Tratar)
- **Arquivo `tarefas.json` inexistente:** criar automaticamente como lista vazia `[]` na primeira leitura/escrita.
- **Frase vazia ou só espaços no `add`:** recusar antes de chamar a API e avisar o usuário.
- **Chave `LLM_API_KEY` ausente no `.env`:** encerrar com mensagem clara explicando qual variável está faltando.
- **Falha de rede ou resposta inválida da API:** capturar o erro, informar o usuário de forma legível e não corromper o `tarefas.json`.

## 4. Fora de Escopo (NÃO construir na v0.1)
- Interface gráfica (GUI) ou web.
- Banco de dados SQL (usaremos apenas `tarefas.json`).
- Edição ou exclusão de tarefas.
- Múltiplos usuários, login ou sincronização na nuvem.