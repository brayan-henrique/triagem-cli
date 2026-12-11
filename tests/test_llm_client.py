import json
from unittest.mock import MagicMock, patch

import openai
import pytest

from triagem.llm_client import extrair_tarefa
from triagem.schemas import TarefaExtraida


def test_extrair_tarefa_texto_vazio() -> None:
    with pytest.raises(ValueError, match="O texto da tarefa não pode estar vazio."):
        extrair_tarefa("")

    with pytest.raises(ValueError, match="O texto da tarefa não pode estar vazio."):
        extrair_tarefa("   \n\t  ")


def _fake_load_dotenv(*_args: object, **_kwargs: object) -> bool:
    return False


def test_extrair_tarefa_chave_ausente(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("triagem.llm_client.load_dotenv", _fake_load_dotenv)
    monkeypatch.delenv("LLM_API_KEY", raising=False)

    with pytest.raises(ValueError, match="LLM_API_KEY não foi configurada."):
        extrair_tarefa("Comprar leite")


def test_extrair_tarefa_sucesso(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test_key")
    monkeypatch.setenv("LLM_MODEL", "test-model")

    mock_payload = {
        "titulo": "Comprar leite",
        "categoria": "pessoal",
        "prioridade": "baixa",
        "prazo": "2026-12-15",
        "proxima_acao": "Ir ao supermercado local",
    }

    mock_completion = MagicMock()
    mock_choice = MagicMock()
    mock_message = MagicMock()
    mock_message.content = json.dumps(mock_payload)
    mock_choice.message = mock_message
    mock_completion.choices = [mock_choice]

    with patch("triagem.llm_client.OpenAI") as mock_openai_cls:
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_client.chat.completions.create.return_value = mock_completion

        resultado = extrair_tarefa("Comprar leite amanhã")

        assert isinstance(resultado, TarefaExtraida)
        assert resultado.titulo == "Comprar leite"
        assert resultado.categoria == "pessoal"
        assert resultado.prioridade == "baixa"
        assert resultado.prazo == "2026-12-15"
        assert resultado.proxima_acao == "Ir ao supermercado local"

        mock_client.chat.completions.create.assert_called_once()


def test_extrair_tarefa_erro_api(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test_key")

    with patch("triagem.llm_client.OpenAI") as mock_openai_cls:
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_request = MagicMock()
        mock_client.chat.completions.create.side_effect = openai.APIConnectionError(
            request=mock_request
        )

        with pytest.raises(RuntimeError, match="Erro ao comunicar com a API de IA"):
            extrair_tarefa("Estudar prova de cálculo")


def test_extrair_tarefa_resposta_invalid_schema(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test_key")

    mock_completion = MagicMock()
    mock_choice = MagicMock()
    mock_message = MagicMock()
    # Faltam campos obrigatórios para o TarefaExtraida
    mock_message.content = json.dumps({"titulo": "Estudar"})
    mock_choice.message = mock_message
    mock_completion.choices = [mock_choice]

    with patch("triagem.llm_client.OpenAI") as mock_openai_cls:
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_client.chat.completions.create.return_value = mock_completion

        with pytest.raises(RuntimeError, match="Erro ao comunicar com a API de IA"):
            extrair_tarefa("Estudar para prova")


def test_extrair_tarefa_resposta_conteudo_none(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test_key")

    mock_completion = MagicMock()
    mock_choice = MagicMock()
    mock_message = MagicMock()
    mock_message.content = None
    mock_choice.message = mock_message
    mock_completion.choices = [mock_choice]

    with patch("triagem.llm_client.OpenAI") as mock_openai_cls:
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_client.chat.completions.create.return_value = mock_completion

        with pytest.raises(RuntimeError, match="A resposta da API de IA foi vazia."):
            extrair_tarefa("Estudar para prova")
