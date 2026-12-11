# AGENTS.md — Regras do Projeto Triagem CLI

## 1. Stack e Ambiente
- Linguagem: Python 3.11+ (ambiente virtual em `.venv`).
- Validação de dados: Pydantic v2.
- CLI: `argparse` (biblioteca padrão do Python).
- Testes: `pytest`.
- Linter/Formatador: `ruff`.
- Variáveis de ambiente: `python-dotenv` lendo `.env` (`LLM_API_KEY`, `LLM_MODEL`).

## 2. Estrutura Obrigatória de Pastas
- `src/triagem/schemas.py` — Modelos Pydantic e tipos literais (contratos).
- `src/triagem/storage.py` — Leitura e escrita segura em `tarefas.json`.
- `src/triagem/llm_client.py` — Comunicação com a API de IA retornando `TarefaExtraida`.
- `src/triagem/cli.py` — Parsing de argumentos e fluxo dos comandos (`add`, `list`, `done`).
- `tests/` — Testes unitários com `pytest` (sempre usando mocks para a API de IA).

## 3. Regras Rígidas de Código e Tipagem
- Tipagem estrita obrigatória em todas as funções (parâmetros e retorno).
- PROIBIDO usar `Any` ou `dict` genérico sem tipagem quando houver um modelo Pydantic disponível.
- PROIBIDO alterar `schemas.py` sem autorização explícita do usuário.
- Funções curtas com responsabilidade única; sem lógica de CLI misturada com lógica de arquivo ou API.
- Nunca gravar chaves de API no código; ler exclusivamente via `os.getenv`.

## 4. Fluxo de Trabalho e Validação
- Antes de editar arquivos, leia `docs/SPEC.md` e a tarefa atual em `docs/TASKS.md`.
- Implemente apenas o escopo da tarefa solicitada.
- Após qualquer alteração, valide rodando:
  1. `ruff check .`
  2. `pytest`
- Não considere uma tarefa concluída enquanto houver erros de tipo no Pylance/Pyright ou falhas no `pytest`.