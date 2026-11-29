from sqlalchemy.orm import Session
from app.domain.models import Auditoria

def registrar(db: Session, usuario_id: int | None, acao: str, entidade: str,
              entidade_id: int | None, detalhes: dict | None = None) -> None:
    """Só adiciona na sessão. Quem chama faz o commit. Assim a ação e o log
    entram juntos ma mesma transação."""
    db.add(Auditoria(usuario_id = usuario_id, acao = acao, entidade = entidade,
                     entidade_id = entidade_id, detalhes = detalhes or {}))