from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.core.security import gerar_hash, verificar_senha, criar_token
from app.domain. enums import Perfil
from app.domain.exceptions import AppError
from app.domain.models import Usuario

def cadastrar_usuario(db: Session, nome: str, email: str, senha: str, consentimento: bool) -> Usuario:
    if db.query(Usuario).filter(Usuario.email == email).first():
        raise AppError(409, "EMAIL_JA_CADASTRADO", "Já existe um usuário com esse e-mail.")

    usuario = Usuario(
        nome=nome,
        email=email,
        senha_hash=gerar_hash(senha),
        perfil=Perfil.CLIENTE,
        consentimento_lgpd=consentimento,
        consentimento_em=datetime.now(timezone.utc) if consentimento else None,
    )

    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario

def autenticar(db: Session, email: str, senha: str) -> tuple[str, Usuario]:
    usuario = db.query(Usuario).filter(Usuario.email == email).first()
    if not usuario or not usuario.ativo or not verificar_senha(senha, usuario.senha_hash):
        raise AppError(401, "CREDENCIAIS_INVALIDAS", "E-mail ou senha inválidos.")
    return criar_token(usuario.id, usuario.perfil.value), usuario