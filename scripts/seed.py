from decimal import Decimal

from app.core.security import gerar_hash
from app.domain.enums import Perfil
from app.domain.models import Estoque, Produto, Unidade, Usuario
from app.infrastructure.database import Base, SessionLocal, engine


def garantir_usuario(db, nome, email, senha, perfil):
    if not db.query(Usuario).filter(Usuario.email == email).first():
        db.add(Usuario(nome=nome, email=email, senha_hash=gerar_hash(senha), perfil=perfil))


def rodar():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Unidade).count() == 0:
            unidades = [
                Unidade(nome="Raízes Boa Viagem", cidade="Recife", cozinha_completa=True),
                Unidade(nome="Raízes Centro", cidade="Caruaru", cozinha_completa=False),
            ]
            produtos = [
                Produto(nome="Tapioca de queijo coalho", preco=Decimal("12.50")),
                Produto(nome="Cuscuz recheado", preco=Decimal("15.90")),
                Produto(nome="Bolo de macaxeira", preco=Decimal("9.00")),
                Produto(nome="Suco de cajá", preco=Decimal("8.00")),
                Produto(nome="Canjica", preco=Decimal("10.00"), sazonal=True),
            ]
            db.add_all(unidades + produtos)
            db.flush()
            for u in unidades:
                for p in produtos:
                    qtd = 0 if (p.sazonal and not u.cozinha_completa) else 20
                    db.add(Estoque(unidade_id=u.id, produto_id=p.id, quantidade=qtd))

        garantir_usuario(db, "Admin", "admin@raizes.com", "Admin@123", Perfil.ADMIN)
        garantir_usuario(db, "Gerente Recife", "gerente@raizes.com", "Gerente@123", Perfil.GERENTE)
        garantir_usuario(db, "Cozinha Recife", "cozinha@raizes.com", "Cozinha@123", Perfil.COZINHA)
        garantir_usuario(db, "Atendente Recife", "atendente@raizes.com", "Atendente@123", Perfil.ATENDENTE)
        garantir_usuario(db, "Cliente Teste", "cliente@raizes.com", "Cliente@123", Perfil.CLIENTE)

        db.commit()
        print("Seed aplicado.")
    finally:
        db.close()


if __name__ == "__main__":
    rodar()