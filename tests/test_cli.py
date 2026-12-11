from pathlib import Path
from unittest.mock import patch

import pytest

from triagem.cli import main
from triagem.schemas import Tarefa, TarefaExtraida
from triagem.storage import salvar_tarefas


def test_cli_add_sucesso(tmp_path: Path) -> None:
    caminho = tmp_path / "tarefas.json"
    extraida_mock = TarefaExtraida(
        titulo="Estudar Pydantic",
        categoria="estudo",
        prioridade="alta",
        prazo="2026-12-31",
        proxima_acao="Ler documentação oficial",
    )

    with patch("triagem.cli.extrair_tarefa", return_value=extraida_mock) as mock_extrair:
        codigo = main(["add", "Estudar Pydantic hoje"], caminho_arquivo=caminho)
        assert codigo == 0
        mock_extrair.assert_called_once_with("Estudar Pydantic hoje")

    tarefas = tmp_path / "tarefas.json"
    assert tarefas.exists()


def test_cli_list_vazia(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    caminho = tmp_path / "tarefas.json"
    codigo = main(["list"], caminho_arquivo=caminho)
    assert codigo == 0
    capturado = capsys.readouterr()
    assert "Nenhuma tarefa cadastrada." in capturado.out


def test_cli_list_com_tarefas_ordenadas(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    caminho = tmp_path / "tarefas.json"
    t1 = Tarefa(id=1, titulo="Tarefa Baixa", categoria="outro", prioridade="baixa", proxima_acao="Fazer depois", concluida=False)
    t2 = Tarefa(id=2, titulo="Tarefa Alta", categoria="trabalho", prioridade="alta", prazo="2026-12-25", proxima_acao="Fazer agora", concluida=True)
    t3 = Tarefa(id=3, titulo="Tarefa Media", categoria="estudo", prioridade="media", proxima_acao="Fazer logo", concluida=False)
    salvar_tarefas(caminho, [t1, t2, t3])

    codigo = main(["list"], caminho_arquivo=caminho)
    assert codigo == 0
    capturado = capsys.readouterr()
    linhas = [l.strip() for l in capturado.out.splitlines() if l.strip()]

    # A ordem esperada por prioridade: alta (t2), media (t3), baixa (t1)
    assert "#2 - Tarefa Alta" in linhas[0]
    assert "[x]" in linhas[0]
    assert "#3 - Tarefa Media" in linhas[2]
    assert "[ ]" in linhas[2]
    assert "#1 - Tarefa Baixa" in linhas[4]
    assert "[ ]" in linhas[4]


def test_cli_done_sucesso(tmp_path: Path) -> None:
    caminho = tmp_path / "tarefas.json"
    t1 = Tarefa(id=1, titulo="Tarefa Teste", categoria="pessoal", prioridade="baixa", proxima_acao="Ação teste", concluida=False)
    salvar_tarefas(caminho, [t1])

    codigo = main(["done", "1"], caminho_arquivo=caminho)
    assert codigo == 0

    from triagem.storage import carregar_tarefas
    tarefas = carregar_tarefas(caminho)
    assert tarefas[0].concluida is True


def test_cli_done_id_inexistente(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    caminho = tmp_path / "tarefas.json"
    codigo = main(["done", "99"], caminho_arquivo=caminho)
    assert codigo == 1
    capturado = capsys.readouterr()
    assert "não foi encontrada" in capturado.err


def test_cli_erro_valor(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    caminho = tmp_path / "tarefas.json"
    with patch("triagem.cli.extrair_tarefa", side_effect=ValueError("Texto vazio")):
        codigo = main(["add", ""], caminho_arquivo=caminho)
        assert codigo == 1
        capturado = capsys.readouterr()
        assert "Erro: Texto vazio" in capturado.err


def test_cli_erro_runtime(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    caminho = tmp_path / "tarefas.json"
    with patch("triagem.cli.extrair_tarefa", side_effect=RuntimeError("Falha na API")):
        codigo = main(["add", "Texto valido"], caminho_arquivo=caminho)
        assert codigo == 1
        capturado = capsys.readouterr()
        assert "Erro: Falha na API" in capturado.err
