from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import exigir_perfil, usuario_atual
from app.api.schemas import UsuarioCreate, UsuarioOut
from app.application.usuario_service import cadastrar_usuario
from app.application.auditoria_service import registrar
from app.domain.enums import Perfil
from app.domain.models import Usuario
from app.infrastructure.database import get_db

router = APIRouter(prefix="/usuarios", tags=["Usuários"])

@router.post("/me", response_model=UsuarioOut, status_code=201)
def cadastrar(dados: UsuarioCreate, db: Session = Depends(get_db)):
    return cadastrar_usuario(db, dados.nome, dados.email, dados.senha, dados.consentimento_lgpd)

@router.get("/me", response_model=UsuarioOut)
def meu_perfil(usuario: Usuario = Depends(usuario_atual)):
    return usuario

@router.get("", response_model=list[UsuarioOut])
def listar(page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100),
           db: Session = Depends(get_db),
           admin: Usuario = Depends(exigir_perfil(Perfil.ADMIN, Perfil.GERENTE))):
    usuarios = db.query(Usuario).offset((page - 1) * limit).limit(limit).all()
    registrar(db, admin.id, "ACESSO_LISTA_USUARIOS", "usuario", None,
              {"page": page, "limit": limit})
    db.commit()
    return usuarios
    