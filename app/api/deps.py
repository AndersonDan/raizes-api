import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.core.security import decodificar_token
from app.domain.exceptions import AppError
from app.domain.models import Usuario
from app.infrastructure.database import get_db
from app.domain.enums import Perfil

bearer = HTTPBearer(auto_error=False)

def usuario_atual(cred: HTTPAuthorizationCredentials | None = Depends(bearer),
                  db: Session = Depends(get_db)) -> Usuario:
    if cred is None:
        raise AppError(401, "NAO_AUTENTICADO", "Token não informado.")
    try:
        dados = decodificar_token(cred.credentials)
    except jwt.PyJWTError:
        raise AppError(401, "TOKEN_INVALIDO", "Token inválido ou expirado.")
    usuario = db.get(Usuario, int(dados["sub"]))
    if not usuario or not usuario.ativo:
        raise AppError(401, "TOKEN_INVALIDO", "Usuário não encontrado ou inativo.")
    return usuario

def exigir_perfil(*perfis):
    def verificador(usuario: Usuario = Depends(usuario_atual)) -> Usuario:
        if usuario.perfil not in perfis:
            raise AppError(403, "SEM_PERMISSAO", "Seu perfil não tem permissão para esta ação.")
        return usuario
    return verificador