import argparse
import sys
from pathlib import Path

from triagem.llm_client import extrair_tarefa
from triagem.schemas import Tarefa, TarefaExtraida
from triagem.storage import adicionar_tarefa, carregar_tarefas, concluir_tarefa


def criar_parser() -> argparse.ArgumentParser:
    """Cria e configura o ArgumentParser para a CLI da Triagem."""
    parser = argparse.ArgumentParser(
        prog="triagem",
        description="Ferramenta de linha de comando para triagem inteligente de tarefas.",
    )
    subparsers = parser.add_subparsers(dest="comando", required=True, help="Subcomandos disponíveis")

    # Comando add
    parser_add = subparsers.add_parser("add", help="Adiciona uma nova tarefa a partir de texto natural.")
    parser_add.add_argument("texto", type=str, help="Frase em linguagem natural descrevendo a tarefa.")

    # Comando list
    subparsers.add_parser("list", help="Lista todas as tarefas cadastradas.")

    # Comando done
    parser_done = subparsers.add_parser("done", help="Marca uma tarefa como concluída pelo ID.")
    parser_done.add_argument("id", type=int, help="Identificador numérico da tarefa.")

    return parser


def ordenar_tarefas(tarefas: list[Tarefa]) -> list[Tarefa]:
    """Ordena as tarefas por prioridade (alta > media > baixa) e depois por ID."""
    prioridade_peso: dict[str, int] = {
        "alta": 0,
        "media": 1,
        "baixa": 2,
    }
    return sorted(
        tarefas,
        key=lambda t: (prioridade_peso.get(t.prioridade, 3), t.id),
    )


def main(argv: list[str] | None = None, caminho_arquivo: Path = Path("tarefas.json")) -> int:
    """Função principal da CLI."""
    parser = criar_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as err:
        return int(err.code) if err.code is not None else 2

    try:
        if args.comando == "add":
            texto: str = args.texto
            extraida: TarefaExtraida = extrair_tarefa(texto)
            tarefa: Tarefa = adicionar_tarefa(caminho_arquivo, extraida)
            print(f"Tarefa adicionada com sucesso! [ID: {tarefa.id}]")
            print(f"  Título: {tarefa.titulo}")
            print(f"  Categoria: {tarefa.categoria}")
            print(f"  Prioridade: {tarefa.prioridade}")
            print(f"  Prazo: {tarefa.prazo or 'Nenhum'}")
            print(f"  Próxima ação: {tarefa.proxima_acao}")
            return 0

        elif args.comando == "list":
            tarefas = carregar_tarefas(caminho_arquivo)
            if not tarefas:
                print("Nenhuma tarefa cadastrada.")
                return 0

            tarefas_ordenadas = ordenar_tarefas(tarefas)
            for t in tarefas_ordenadas:
                status = "[x]" if t.concluida else "[ ]"
                prazo_str = f" | Prazo: {t.prazo}" if t.prazo else ""
                print(f"{status} #{t.id} - {t.titulo} ({t.categoria} | {t.prioridade}{prazo_str})")
                print(f"      Próxima ação: {t.proxima_acao}")
            return 0

        elif args.comando == "done":
            tarefa_id: int = args.id
            tarefa_concluida: Tarefa | None = concluir_tarefa(caminho_arquivo, tarefa_id)
            if tarefa_concluida is None:
                print(f"Erro: Tarefa com ID {tarefa_id} não foi encontrada.", file=sys.stderr)
                return 1

            print(f"Tarefa #{tarefa_concluida.id} marcada como concluída!")
            return 0



        return 0

    except (ValueError, RuntimeError) as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 1
