# Triagem CLI

Ferramenta de linha de comando (CLI) em Python que recebe frases soltas em linguagem natural, utiliza IA via Structured Outputs para extrair e estruturar tarefas, e gerencia um banco de dados local em JSON (`tarefas.json`).

O projeto adota uma arquitetura **Contract-First** utilizando **Pydantic v2** para garantir contratos estritos de validação de dados entre o cliente de IA, o armazenamento local e a interface de linha de comando.

---

## 1. Pré-requisitos e Instalação (Windows / PowerShell)

Certifique-se de ter o **Python 3.11+** instalado em sua máquina.

1. **Clone o repositório e navegue até a pasta do projeto:**
   ```powershell
   cd c:\projects\triagem-cli
   ```

2. **Crie e ative o ambiente virtual (`.venv`):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. **Instale o pacote em modo editável:**
   ```powershell
   pip install -e .
   ```

4. **Configure as variáveis de ambiente:**
   Copie o arquivo de exemplo `.env.example` para `.env` e preencha sua chave de API da IA:
   ```powershell
   Copy-Item .env.example .env
   ```
   Edite o arquivo `.env` gerado e defina sua `LLM_API_KEY` e `LLM_MODEL`:
   ```env
   LLM_API_KEY=sua_chave_aqui
   LLM_MODEL=llama-3.3-70b-versatile
   ```

---

## 2. Exemplos de Uso

A CLI suporta exatamente três subcomandos principais (`add`, `list`, `done`).

### Adicionar Tarefa (`add`)
Recebe uma frase em linguagem natural, envia para a IA e armazena a tarefa estruturada:
```powershell
python -m triagem add "Revisar o capítulo de Pydantic na documentação até sexta-feira"
```
**Saída esperada no terminal:**
```text
Tarefa adicionada com sucesso! [ID: 1]
  Título: Revisar Pydantic
  Categoria: estudo
  Prioridade: alta
  Prazo: 2026-06-15
  Próxima ação: Abrir a documentação oficial do Pydantic v2
```

### Listar Tarefas (`list`)
Exibe todas as tarefas cadastradas, ordenadas por prioridade (`alta` > `media` > `baixa`) e ID:
```powershell
python -m triagem list
```
**Saída esperada no terminal:**
```text
[ ] #1 - Revisar Pydantic (estudo | alta | Prazo: 2026-06-15)
      Próxima ação: Abrir a documentação oficial do Pydantic v2
```

### Concluir Tarefa (`done`)
Marca uma tarefa como concluída pelo seu ID numérico:
```powershell
python -m triagem done 1
```
**Saída esperada no terminal:**
```text
Tarefa #1 marcada como concluída!
```

---

## 3. Testes e Qualidade de Código

Para garantir a qualidade, tipagem estrita e funcionamento correto da aplicação:

1. **Executar os testes unitários (com pytest):**
   ```powershell
   pytest
   ```

2. **Executar o linter e verificador de código (com ruff):**
   ```powershell
   ruff check .
   ```
