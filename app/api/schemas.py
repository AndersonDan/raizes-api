from pydantic import BaseModel, EmailStr, Field, field_validator
from app.domain.enums import Perfil, CanalPedido, StatusPagamento, StatusPedido
from decimal import Decimal
from typing import Literal
from datetime import datetime

class UsuarioCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    email: EmailStr
    senha: str = Field(min_length=8, max_length=72)
    consentimento_lgpd: bool

class LoginIn(BaseModel):
    email: EmailStr
    senha: str

class UsuarioOut(BaseModel):
    id: int
    nome: str
    email: EmailStr
    perfil: Perfil
    model_config = {"from_attributes": True}

class TokenOut(BaseModel):
    accessToken: str
    tokenType: str = "Bearer"
    expiresIn: int
    user: UsuarioOut

class UnidadeOut(BaseModel):
    id: int
    nome: str
    cidade: str
    cozinha_completa: bool
    model_config = {"from_attributes": True}

class ProdutoCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    preco: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    sazonal: bool = False

class ProdutoOut(BaseModel):
    id: int
    nome: str
    preco: Decimal
    sazonal: bool
    ativo: bool
    model_config = {"from_attributes": True}

class MovimentacaoIn(BaseModel):
    unidadeId: int
    produtoId: int
    tipo: Literal["ENTRADA", "SAIDA"]
    quantidade: int = Field(gt=0)

class EstoqueOut(BaseModel):
    unidadeId: int
    produtoId: int
    produto: str
    quantidade: int

class ItemIn(BaseModel):
    produtoId: int
    quantidade: int = Field(gt=0, le=50)

class PedidoCreate(BaseModel):
    canalPedido: CanalPedido            # obrigatório: sem valor padrão
    unidadeId: int
    itens: list[ItemIn] = Field(min_length=1)
    formaPagamento: str = Field(default="MOCK", max_length=30)

    @field_validator("itens")
    @classmethod
    def sem_repetidos(cls, v):
        ids = [i.produtoId for i in v]
        if len(ids) != len(set(ids)):
            raise ValueError("Produto repetido na lista de itens.")
        return v

class ItemOut(BaseModel):
    produtoId: int
    quantidade: int
    precoUnitario: Decimal

class PedidoOut(BaseModel):
    pedidoId: int
    canalPedido: CanalPedido
    unidadeId: int
    status: StatusPedido
    total: Decimal
    itens: list[ItemOut]
    createdAt: datetime

class StatusIn(BaseModel):
    status: StatusPedido

class PagamentoIn(BaseModel):
    pedidoId: int
    simulacao: Literal["APROVADO", "RECUSADO", "FALHA"] = "APROVADO"

class PagamentoOut(BaseModel):
    pagamentoId: int
    pedidoId: int
    status: StatusPagamento
    statusPedido: StatusPedido
    valor: Decimal
    codigoTransacao: str
    mensagem: str

class AuditoriaOut(BaseModel):
    id: int
    usuarioId: int | None
    acao: str
    entidade: str
    endidadeId: int | None
    detalhes: dict
    createdAt: datetime