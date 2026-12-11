from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Categoria = Literal["estudo", "trabalho", "pessoal", "projeto", "outro"]
Prioridade = Literal["baixa", "media", "alta"]


class TarefaExtraida(BaseModel):
    """Contrato do que a API de IA e obrigada a devolver."""

    model_config = ConfigDict(extra="forbid")

    titulo: str = Field(
        ...,
        min_length=3,
        max_length=60,
        description="Titulo curto e claro da tarefa.",
    )
    categoria: Categoria = Field(
        ...,
        description="Categoria principal da tarefa.",
    )
    prioridade: Prioridade = Field(
        ...,
        description="Nivel de urgencia: baixa, media ou alta.",
    )
    prazo: str | None = Field(
        default=None,
        pattern=r"^\d{4}-\d{2}-\d{2}$",
        description="Data limite no formato YYYY-MM-DD, ou null se nao informada.",
    )
    proxima_acao: str = Field(
        ...,
        min_length=3,
        max_length=120,
        description="Primeiro passo pratico e imediato para comecar a tarefa.",
    )


class Tarefa(TarefaExtraida):
    """Contrato completo da tarefa salva em tarefas.json."""

    id: int = Field(..., ge=1, description="Identificador numerico sequencial.")
    concluida: bool = Field(default=False, description="Indica se a tarefa foi finalizada.")