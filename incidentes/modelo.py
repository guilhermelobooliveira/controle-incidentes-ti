"""Modelo e persistência local do registro de incidentes."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile

PRIORIDADES = ("baixa", "media", "alta", "critica")
STATUS = ("aberto", "em_atendimento", "resolvido", "encerrado")


def agora_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@dataclass
class Incidente:
    id: str
    titulo: str
    descricao: str
    categoria: str
    prioridade: str
    status: str
    criado_em: str
    atualizado_em: str


class RegistroIncidentes:
    """Armazena incidentes em JSON local. Não é um serviço multiusuário."""

    def __init__(self, arquivo: str | Path):
        self.arquivo = Path(arquivo)

    def _ler(self) -> list[Incidente]:
        if not self.arquivo.exists():
            return []
        try:
            conteudo = json.loads(self.arquivo.read_text(encoding="utf-8"))
            if not isinstance(conteudo, list):
                raise ValueError("A raiz do arquivo JSON deve ser uma lista.")
            return [Incidente(**item) for item in conteudo]
        except (json.JSONDecodeError, TypeError, KeyError) as exc:
            raise ValueError(f"Arquivo de incidentes inválido: {self.arquivo}") from exc

    def _salvar(self, incidentes: list[Incidente]) -> None:
        self.arquivo.parent.mkdir(parents=True, exist_ok=True)
        texto = json.dumps([asdict(i) for i in incidentes], ensure_ascii=False, indent=2) + "\n"
        temporario = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.arquivo.parent,
                                             delete=False) as f:
                temporario = f.name
                f.write(texto)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temporario, self.arquivo)
        finally:
            if temporario and os.path.exists(temporario):
                os.unlink(temporario)

    def listar(self, status: str | None = None, prioridade: str | None = None) -> list[Incidente]:
        itens = self._ler()
        if status:
            itens = [i for i in itens if i.status == status]
        if prioridade:
            itens = [i for i in itens if i.prioridade == prioridade]
        return sorted(itens, key=lambda i: i.criado_em)

    def criar(self, titulo: str, descricao: str, categoria: str, prioridade: str) -> Incidente:
        titulo, descricao, categoria = titulo.strip(), descricao.strip(), categoria.strip()
        if not titulo or not descricao or not categoria:
            raise ValueError("Título, descrição e categoria são obrigatórios.")
        if prioridade not in PRIORIDADES:
            raise ValueError("Prioridade inválida. Opções: baixa, media, alta, critica.")
        itens = self._ler()
        numeros = [int(i.id.split("-")[1]) for i in itens
                   if i.id.startswith("INC-") and i.id.split("-")[1].isdigit()]
        novo_id = f"INC-{max(numeros, default=0) + 1:04d}"
        instante = agora_iso()
        novo = Incidente(novo_id, titulo, descricao, categoria, prioridade, "aberto", instante, instante)
        itens.append(novo)
        self._salvar(itens)
        return novo

    def atualizar(self, incidente_id: str, status: str | None = None,
                  prioridade: str | None = None) -> Incidente:
        if status is None and prioridade is None:
            raise ValueError("Informe ao menos --status ou --prioridade.")
        if status is not None and status not in STATUS:
            raise ValueError("Status inválido. Opções: aberto, em_atendimento, resolvido, encerrado.")
        if prioridade is not None and prioridade not in PRIORIDADES:
            raise ValueError("Prioridade inválida. Opções: baixa, media, alta, critica.")
        itens = self._ler()
        for item in itens:
            if item.id == incidente_id.upper():
                if status is not None:
                    item.status = status
                if prioridade is not None:
                    item.prioridade = prioridade
                item.atualizado_em = agora_iso()
                self._salvar(itens)
                return item
        raise ValueError(f"Incidente não encontrado: {incidente_id}.")
