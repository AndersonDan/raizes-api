from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import exigir_perfil
from app.api.schemas import AuditoriaOut
from app.domain.enums import Perfil
from app.domain.models import Auditoria, Usuario
from app.infrastructure.database import get_db
router = APIRouter(prefix="/auditoria", tags=["Auditoria"])

@router.get("", response_model=list[AuditoriaOut])
def listar(acao: str = None, entidade: str | None = None,
           page: int = Query(1,ge=1), limit: int = Query(10, ge=1, le=100),
           db: Session = Depends(get_db),
           _: Usuario = Depends(exigir_perfil(Perfil.GERENTE, Perfil.ADMIN))):
    q = db.query(Auditoria)
    if acao:
        q = q.filter(Auditoria.acao == acao)
    if entidade:
        q = q.filter(Auditoria.entidade == entidade)
    registros = q.order_by(Auditoria.id.desc()).offset((page -1) * limit).limit(limit).all()
    return [AuditoriaOut(id=r.id, usuarioId=r.usuario_id, acao=r.acao, entidade=r.entidade,
                         endidadeId=r.entidade_id, detalhes=r.detalhes, createdAt=r.criado_em)
            for r in registros]