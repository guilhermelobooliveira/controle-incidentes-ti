"""Interface de linha de comando para controle local de incidentes."""
import argparse

from .modelo import PRIORIDADES, STATUS, RegistroIncidentes


def montar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Controle demonstrativo de incidentes de TI (JSON local).")
    parser.add_argument("--arquivo", default="dados/incidentes.json",
                        help="caminho do arquivo JSON (padrão: dados/incidentes.json)")
    comandos = parser.add_subparsers(dest="comando", required=True)

    criar = comandos.add_parser("criar", help="registrar um incidente")
    criar.add_argument("--titulo", required=True)
    criar.add_argument("--descricao", required=True)
    criar.add_argument("--categoria", required=True, help="ex.: rede, acesso, aplicação")
    criar.add_argument("--prioridade", required=True, choices=PRIORIDADES)

    listar = comandos.add_parser("listar", help="listar incidentes")
    listar.add_argument("--status", choices=STATUS)
    listar.add_argument("--prioridade", choices=PRIORIDADES)

    atualizar = comandos.add_parser("atualizar", help="alterar status e/ou prioridade")
    atualizar.add_argument("id", help="identificador, por exemplo INC-0001")
    atualizar.add_argument("--status", choices=STATUS)
    atualizar.add_argument("--prioridade", choices=PRIORIDADES)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = montar_parser().parse_args(argv)
    registro = RegistroIncidentes(args.arquivo)
    try:
        if args.comando == "criar":
            item = registro.criar(args.titulo, args.descricao, args.categoria, args.prioridade)
            print(f"Criado {item.id}: {item.titulo} [{item.prioridade}/{item.status}]")
        elif args.comando == "atualizar":
            item = registro.atualizar(args.id, args.status, args.prioridade)
            print(f"Atualizado {item.id}: [{item.prioridade}/{item.status}]")
        else:
            itens = registro.listar(args.status, args.prioridade)
            if not itens:
                print("Nenhum incidente encontrado.")
            else:
                print("ID         PRIORIDADE STATUS           CATEGORIA      TÍTULO")
                for item in itens:
                    print(f"{item.id:<10} {item.prioridade:<10} {item.status:<16} "
                          f"{item.categoria[:14]:<14} {item.titulo}")
    except (ValueError, OSError) as exc:
        print(f"Erro: {exc}")
        return 1
    return 0
