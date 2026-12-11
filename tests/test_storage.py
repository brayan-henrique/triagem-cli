from pathlib import Path

from triagem.schemas import Tarefa, TarefaExtraida
from triagem.storage import (
    adicionar_tarefa,
    carregar_tarefas,
    concluir_tarefa,
    salvar_tarefas,
)


def test_carregar_tarefas_arquivo_inexistente(tmp_path: Path) -> None:
    caminho = tmp_path / "tarefas.json"
    assert not caminho.exists()

    tarefas = carregar_tarefas(caminho)
    assert tarefas == []
    assert caminho.exists()
    assert caminho.read_text(encoding="utf-8").strip() == "[]"


def test_salvar_e_carregar_tarefas(tmp_path: Path) -> None:
    caminho = tmp_path / "tarefas.json"
    tarefa_original = Tarefa(
        id=1,
        titulo="Estudar Python 3.11",
        categoria="estudo",
        prioridade="alta",
        prazo="2026-12-31",
        proxima_acao="Ler documentação oficial",
        concluida=False,
    )

    salvar_tarefas(caminho, [tarefa_original])
    carregadas = carregar_tarefas(caminho)

    assert len(carregadas) == 1
    assert carregadas[0] == tarefa_original


def test_adicionar_tarefa_sequencial(tmp_path: Path) -> None:
    caminho = tmp_path / "tarefas.json"

    extraida1 = TarefaExtraida(
        titulo="Comprar leite",
        categoria="pessoal",
        prioridade="baixa",
        prazo=None,
        proxima_acao="Ir ao supermercado",
    )
    extraida2 = TarefaExtraida(
        titulo="Relatório de vendas",
        categoria="trabalho",
        prioridade="media",
        prazo="2026-12-20",
        proxima_acao="Exportar dados da planilha",
    )

    t1 = adicionar_tarefa(caminho, extraida1)
    assert t1.id == 1
    assert t1.concluida is False
    assert t1.titulo == "Comprar leite"

    t2 = adicionar_tarefa(caminho, extraida2)
    assert t2.id == 2
    assert t2.concluida is False
    assert t2.titulo == "Relatório de vendas"

    carregadas = carregar_tarefas(caminho)
    assert len(carregadas) == 2
    assert carregadas[0].id == 1
    assert carregadas[1].id == 2


def test_concluir_tarefa_existente(tmp_path: Path) -> None:
    caminho = tmp_path / "tarefas.json"
    extraida = TarefaExtraida(
        titulo="Refatorar módulo",
        categoria="projeto",
        prioridade="alta",
        prazo=None,
        proxima_acao="Criar branch de refatoração",
    )
    adicionar_tarefa(caminho, extraida)

    resultado = concluir_tarefa(caminho, 1)
    assert resultado is not None
    assert resultado.id == 1
    assert resultado.concluida is True

    carregadas = carregar_tarefas(caminho)
    assert len(carregadas) == 1
    assert carregadas[0].concluida is True


def test_concluir_tarefa_inexistente(tmp_path: Path) -> None:
    caminho = tmp_path / "tarefas.json"
    extraida = TarefaExtraida(
        titulo="Tarefa qualquer",
        categoria="outro",
        prioridade="baixa",
        prazo=None,
        proxima_acao="Ação qualquer",
    )
    adicionar_tarefa(caminho, extraida)

    resultado = concluir_tarefa(caminho, 99)
    assert resultado is None

    carregadas = carregar_tarefas(caminho)
    assert len(carregadas) == 1
    assert carregadas[0].concluida is False
