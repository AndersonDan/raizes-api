from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import usuario_atual
from app.api.schemas import PagamentoIn, PagamentoOut
from app.application.pedido_service import pagar_pedido
from app.domain.enums import StatusPagamento
from app.domain.models import Usuario
from app.infrastructure.database import get_db

router = APIRouter(prefix="/pagamentos", tags=["Pagamentos"])


@router.post("", response_model=PagamentoOut, status_code=201)
def pagar(dados: PagamentoIn, db: Session = Depends(get_db),
          usuario: Usuario = Depends(usuario_atual)):
    pagamento, pedido = pagar_pedido(db, usuario, dados.pedidoId, dados.simulacao)
    aprovado = pagamento.status == StatusPagamento.APROVADO
    mensagem = "Pagamento aprovado." if aprovado else pagamento.resposta_gateway["reason"]
    return PagamentoOut(
        pagamentoId=pagamento.id, pedidoId=pedido.id, status=pagamento.status,
        statusPedido=pedido.status, valor=pagamento.valor,
        codigoTransacao=pagamento.codigo_transacao, mensagem=mensagem,
    )