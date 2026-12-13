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

    exemplo_json = json.dumps(
        {
            "titulo": "Estudar capítulo 2",
            "categoria": "estudo",
            "prioridade": "alta",
            "prazo": "2026-12-31",
            "proxima_acao": "Abrir o livro na página 45",
        },
        ensure_ascii=False,
        indent=2,
    )

    system_prompt = (
        f"Hoje é {data_hoje}.\n"
        "Você é um assistente de triagem de tarefas. Analise a frase do usuário e extraia as informações no formato JSON estrito.\n"
        "Retorne APENAS um objeto JSON com os seguintes campos obrigatórios em português:\n"
        "- titulo: string curta e clara (3 a 60 caracteres).\n"
        '- categoria: exatamente uma entre "estudo", "trabalho", "pessoal", "projeto", "outro".\n'
        '- prioridade: exatamente uma entre "baixa", "media", "alta".\n'
        "- prazo: string no formato YYYY-MM-DD ou null se não houver data na frase.\n"
        "- proxima_acao: primeiro passo prático e imediato (3 a 120 caracteres).\n\n"
        "Use EXATAMENTE os nomes das chaves em português. Nunca traduza 'titulo' para 'title'.\n\n"
        f"Exemplo de formato de saída esperado:\n{exemplo_json}"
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
