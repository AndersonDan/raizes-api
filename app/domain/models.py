from decimal import Decimal
from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, UniqueConstraint, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.infrastructure.database import Base
from datetime import datetime, timezone

from app.domain.enums import Perfil, CanalPedido, StatusPagamento, StatusPedido

class Unidade(Base):
    __tablename__ = "unidades"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    cidade: Mapped[str] = mapped_column(String(80))
    cozinha_completa: Mapped[bool] = mapped_column(default=True)
    estoques: Mapped[list["Estoque"]] = relationship(back_populates="unidade")

class Produto(Base):
    __tablename__ = "produtos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    preco: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    sazonal: Mapped[bool] = mapped_column(default=False)
    ativo: Mapped[bool] = mapped_column(default=True)
    estoques: Mapped[list["Estoque"]] = relationship(back_populates="produto")

class Estoque(Base):
    __tablename__ = "estoques"
    __table_args__ = (
        UniqueConstraint("unidade_id", "produto_id"),
        CheckConstraint("quantidade >= 0"),
    )

    id: Mapped[int] = mapped_column(primary_key= True)
    unidade_id: Mapped[int] = mapped_column(ForeignKey("unidades.id"))
    produto_id: Mapped[int] = mapped_column(ForeignKey("produtos.id"))
    quantidade: Mapped[int] = mapped_column(default=0)
    unidade: Mapped["Unidade"] = relationship(back_populates="estoques")
    produto: Mapped["Produto"] = relationship(back_populates="estoques")


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    senha_hash: Mapped[str] = mapped_column(String(128))
    perfil: Mapped[Perfil] = mapped_column(default=Perfil.CLIENTE)
    ativo: Mapped[bool] = mapped_column(default=True)
    consentimento_lgpd: Mapped[bool] = mapped_column(default=False)
    consentimento_em: Mapped[datetime | None] = mapped_column(default=None)
    criado_em: Mapped[datetime] = mapped_column(default=lambda:datetime.now(timezone.utc))

class Pedido(Base):
    __tablename__= "pedidos"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    unidade_id: Mapped[int] = mapped_column(ForeignKey("unidades.id"), index=True)
    canal_pedido: Mapped[CanalPedido] = mapped_column(index=True)
    status: Mapped[StatusPedido] = mapped_column(
        default=StatusPedido.AGUARDANDO_PAGAMENTO, index=True)
    total: Mapped[Decimal] = mapped_column(Numeric(10,2))
    forma_pagamento: Mapped[str] = mapped_column(String(30))
    criado_em: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
    atualizado_em: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc))

    itens: Mapped[list["ItemPedido"]] = relationship(
        back_populates="pedido", cascade="all, delete-orphan")
    pagamentos: Mapped[list["Pagamento"]] = relationship(back_populates="pedido")

class ItemPedido(Base):
    __tablename__ = "itens_pedido"
    __table_args__ = (CheckConstraint("quantidade > 0"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id"))
    produto_id: Mapped[int] = mapped_column(ForeignKey("produtos.id"))
    quantidade: Mapped[int]
    preco_unitario: Mapped[Decimal] = mapped_column(Numeric(10,2)) #preço no momento

    pedido: Mapped["Pedido"] = relationship(back_populates="itens")
    produto: Mapped["Produto"] = relationship()

class Pagamento(Base):
    __tablename__ = "pagamnentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id"),  index=True)
    status: Mapped[StatusPagamento]
    valor: Mapped[Decimal] = mapped_column(Numeric(10,2))
    forma_pagamento: Mapped[str] = mapped_column(String(30))
    codigo_transacao: Mapped[str] = mapped_column(String(40))
    resposta_gateway: Mapped[dict] = mapped_column(JSON)
    criado_em: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
    pedido: Mapped["Pedido"] = relationship(back_populates= "pagamentos")

class Auditoria(Base):
    __tablename__ = "auditoria"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int | None] = mapped_column(
        ForeignKey("usuarios.id"), index=True, default=None)
    acao: Mapped[str] = mapped_column(String(50), index=True)
    entidade: Mapped[str] = mapped_column(String(30), index=True)
    entidade_id: Mapped[int | None] = mapped_column(default=None)
    detalhes: Mapped[dict] = mapped_column(JSON, default=dict)
    criado_em: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))