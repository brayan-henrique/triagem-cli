# TASKS — Triagem CLI (v0.1)

Execute **1 tarefa por sessão limpa** no Cline. Só avance após `ruff check .` e `pytest` passarem sem erros e o commit ser feito.

---

## Tarefa 1 — Armazenamento Local (`storage.py`)
- **Arquivos alvo:** `src/triagem/storage.py` e `tests/test_storage.py`
- **O que fazer:**
  - Criar `carregar_tarefas(caminho: Path) -> list[Tarefa]` (se o arquivo não existir, cria com `[]` e retorna lista vazia).
  - Criar `salvar_tarefas(caminho: Path, tarefas: list[Tarefa]) -> None` (salva JSON formatado com UTF-8).
  - Criar `adicionar_tarefa(caminho: Path, extraida: TarefaExtraida) -> Tarefa` (gera próximo `id` sequencial, cria `Tarefa`, salva e retorna).
  - Criar `concluir_tarefa(caminho: Path, tarefa_id: int) -> Tarefa | None` (marca `concluida=True`, salva e retorna a tarefa; retorna `None` se o ID não existir).
- **Critério de aceite:** Testes em `test_storage.py` usando `tmp_path` do pytest cobrindo arquivo inexistente, adição sequencial, listagem e conclusão (ID existente e inexistente).

## Tarefa 2 — Cliente de IA com Structured Outputs (`llm_client.py`)
- **Arquivos alvo:** `src/triagem/llm_client.py` e `tests/test_llm_client.py`
- **O que fazer:**
  - Ler `LLM_API_KEY` e `LLM_MODEL` do `.env` usando `python-dotenv`. Se `LLM_API_KEY` estiver ausente, levantar erro claro (`ValueError`).
  - Criar `extrair_tarefa(texto: str) -> TarefaExtraida` chamando a API configurada (Groq/OpenAI-compatible ou Gemini) exigindo resposta JSON validada pelo schema `TarefaExtraida`.
  - Recusar `texto` vazio ou só espaços antes de chamar a API.
  - Capturar erros de rede/API e lançar uma exceção amigável (`RuntimeError`).
- **Critério de aceite:** Testes em `test_llm_client.py` usando **mocks** (sem chamar a internet) validando: texto vazio, chave ausente, resposta JSON válida convertida em `TarefaExtraida` e erro de rede tratado.

## Tarefa 3 — Interface de Linha de Comando (`cli.py` e `__main__.py`)
- **Arquivos alvo:** `src/triagem/cli.py`, `src/triagem/__main__.py` e `tests/test_cli.py`
- **O que fazer:**
  - Implementar os subcomandos `add "<texto>"`, `list` e `done <id>` com `argparse`, seguindo exatamente o `docs/SPEC.md`.
  - No `list`, ordenar por prioridade (`alta` > `media` > `baixa`) e exibir `[ ]` ou `[x]`.
  - Criar `src/triagem/__main__.py` chamando a função principal para permitir rodar com `python -m triagem`.
- **Critério de aceite:** Testes em `test_cli.py` validando os 3 comandos (com mock em `extrair_tarefa`), incluindo lista vazia e `done` com ID inexistente.

## Tarefa 4 — Teste Real e Documentação (`README.md`)
- **Arquivos alvo:** `README.md`
- **O que fazer:**
  - Testar no terminal real com sua chave no `.env`: `python -m triagem add "..."`, `python -m triagem list` e `python -m triagem done 1`.
  - Escrever um `README.md` limpo explicando o projeto, como instalar e exemplos de uso.
- **Critério de aceite:** Fluxo completo funcionando no terminal real e `ruff check .` + `pytest` 100% verdes.