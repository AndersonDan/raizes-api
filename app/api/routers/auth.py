from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.schemas import LoginIn, TokenOut, UsuarioOut
from app.application.usuario_service import autenticar
from app.core.config import TOKEN_EXPIRA_MINUTOS
from app.infrastructure.database import get_db

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/loguin", response_model=TokenOut)
def longin(dados: LoginIn, db: Session = Depends(get_db)):
    token, usuario = autenticar(db, dados.email, dados.senha)
    return TokenOut(accessToken=token,
                    expiresIn=TOKEN_EXPIRA_MINUTOS * 60,
                    user=UsuarioOut.model_validate(usuario))
