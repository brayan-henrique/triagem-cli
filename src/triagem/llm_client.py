import json
import os
from datetime import date

import openai
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import ValidationError

from triagem.schemas import TarefaExtraida


def extrair_tarefa(texto: str) -> TarefaExtraida:
    """Envia a frase em linguagem natural para a IA e retorna uma TarefaExtraida."""
    if not texto or not texto.strip():
        raise ValueError("O texto da tarefa não pode estar vazio.")

    load_dotenv()
    api_key = os.getenv("LLM_API_KEY")
    if not api_key or not api_key.strip():
        raise ValueError("A variável de ambiente LLM_API_KEY não foi configurada.")

    model = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    base_url = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")

    data_hoje = date.today().isoformat()
    schema_json = json.dumps(TarefaExtraida.model_json_schema(), ensure_ascii=False)

    system_prompt = (
        f"Hoje é {data_hoje}.\n"
        "Você é um assistente de triagem de tarefas. Analise a frase do usuário e extraia as informações no formato JSON estrito.\n"
        f"O JSON retornado DEVE seguir rigorosamente este JSON Schema:\n{schema_json}"
    )

    try:
        client = OpenAI(api_key=api_key, base_url=base_url)
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": texto},
            ],
            response_format={"type": "json_object"},
        )
        content = completion.choices[0].message.content
        if content is None:
            raise RuntimeError("A resposta da API de IA foi vazia.")

        return TarefaExtraida.model_validate_json(content)
    except (openai.APIError, ValidationError, json.JSONDecodeError) as err:
        raise RuntimeError(f"Erro ao comunicar com a API de IA: {err}") from err
