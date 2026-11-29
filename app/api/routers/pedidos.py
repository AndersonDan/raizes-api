from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import exigir_perfil, usuario_atual
from app.api.schemas import ItemOut, PedidoCreate, PedidoOut, StatusIn
from app.application.pedido_service import (alterar_status, criar_pedido,
                                            listar_pedidos, obter_pedido)
from app.domain.enums import CanalPedido, Perfil, StatusPedido
from app.domain.models import Pedido, Usuario
from app.infrastructure.database import get_db

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


def _saida(p: Pedido) -> PedidoOut:
    return PedidoOut(
        pedidoId=p.id, canalPedido=p.canal_pedido, unidadeId=p.unidade_id,
        status=p.status, total=p.total, createdAt=p.criado_em,
        itens=[ItemOut(produtoId=i.produto_id, quantidade=i.quantidade,
                       precoUnitario=i.preco_unitario) for i in p.itens],
    )


@router.post("", response_model=PedidoOut, status_code=201)
def criar(dados: PedidoCreate, db: Session = Depends(get_db),
          usuario: Usuario = Depends(exigir_perfil(Perfil.CLIENTE, Perfil.ATENDENTE))):
    itens = [(i.produtoId, i.quantidade) for i in dados.itens]
    pedido = criar_pedido(db, usuario, dados.canalPedido, dados.unidadeId,
                          itens, dados.formaPagamento)
    return _saida(pedido)


@router.get("", response_model=list[PedidoOut])
def listar(canalPedido: CanalPedido | None = None,
           status_pedido: StatusPedido | None = Query(None, alias="status"),
           unidadeId: int | None = None,
           page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100),
           db: Session = Depends(get_db), usuario: Usuario = Depends(usuario_atual)):
    pedidos = listar_pedidos(db, usuario, canalPedido, status_pedido, unidadeId, page, limit)
    return [_saida(p) for p in pedidos]


@router.get("/{pedido_id}", response_model=PedidoOut)
def consultar(pedido_id: int, db: Session = Depends(get_db),
              usuario: Usuario = Depends(usuario_atual)):
    return _saida(obter_pedido(db, usuario, pedido_id))


@router.patch("/{pedido_id}/status", response_model=PedidoOut)
def mudar_status(pedido_id: int, dados: StatusIn, db: Session = Depends(get_db),
                 usuario: Usuario = Depends(exigir_perfil(Perfil.COZINHA, Perfil.ATENDENTE,
                                                          Perfil.GERENTE, Perfil. ADMIN))):
    return _saida(alterar_status(db, usuario, pedido_id, dados.status))