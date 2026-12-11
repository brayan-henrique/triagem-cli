import json
from pathlib import Path

from triagem.schemas import Tarefa, TarefaExtraida


def carregar_tarefas(caminho: Path) -> list[Tarefa]:
    """Lê o arquivo JSON e retorna a lista de tarefas.
    Se o arquivo não existir, cria-o como uma lista vazia [] e retorna [].
    """
    if not caminho.exists():
        caminho.parent.mkdir(parents=True, exist_ok=True)
        salvar_tarefas(caminho, [])
        return []

    with caminho.open("r", encoding="utf-8") as f:
        dados = json.load(f)

    return [Tarefa.model_validate(item) for item in dados]


def salvar_tarefas(caminho: Path, tarefas: list[Tarefa]) -> None:
    """Salva a lista de tarefas no arquivo JSON formatado em UTF-8."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    dados = [t.model_dump(mode="json") for t in tarefas]
    with caminho.open("w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


def adicionar_tarefa(caminho: Path, extraida: TarefaExtraida) -> Tarefa:
    """Adiciona uma nova tarefa gerando id sequencial e concluida=False."""
    tarefas = carregar_tarefas(caminho)
    novo_id = max((t.id for t in tarefas), default=0) + 1
    nova_tarefa = Tarefa(
        **extraida.model_dump(),
        id=novo_id,
        concluida=False,
    )
    tarefas.append(nova_tarefa)
    salvar_tarefas(caminho, tarefas)
    return nova_tarefa


def concluir_tarefa(caminho: Path, tarefa_id: int) -> Tarefa | None:
    """Marca a tarefa com o tarefa_id como concluida=True.
    Retorna a tarefa atualizada ou None se o ID não for encontrado.
    """
    tarefas = carregar_tarefas(caminho)
    tarefa_encontrada: Tarefa | None = None

    for idx, t in enumerate(tarefas):
        if t.id == tarefa_id:
            tarefa_encontrada = t.model_copy(update={"concluida": True})
            tarefas[idx] = tarefa_encontrada
            break

    if tarefa_encontrada is not None:
        salvar_tarefas(caminho, tarefas)

    return tarefa_encontrada
