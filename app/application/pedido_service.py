from decimal import Decimal
from sqlalchemy.orm import Session
from app.application.catalogo_service import obter_unidade
from app.domain.enums import CanalPedido, Perfil, StatusPagamento, StatusPedido
from app.domain.exceptions import AppError
from app.domain.models import  Estoque, ItemPedido, Pagamento, Pedido, Produto, Usuario
from app.domain.regras import TRANSICOES
from app.infrastructure. pagamento_mock import GatewayIndisponivel, solicitar_pagamento
from app.application.auditoria_service import registrar

def _estoque_travado(db: Session, unidade_id: int, produto_id: int) -> Estoque | None:
    return (db.query(Estoque).filter(Estoque.unidade_id == unidade_id, Estoque.produto_id == produto_id).with_for_update().first())


def criar_pedido(db: Session, usuario: Usuario, canal: CanalPedido, unidade_id: int,
                 itens: list[tuple[int, int]], forma_pagamento: str) -> Pedido:
    obter_unidade(db, unidade_id)

    # Validar tudo antes de alterar qualquer coisa
    linhas = []
    faltas = []

    for i, (Produto_id, quantidade) in enumerate(itens):
        produto = db.get(Produto, Produto_id)

        if not produto or not produto.ativo:
            raise AppError(404, "PRODUTO_NAO_ENCONTRADO", "Produto não encontrado.",
                           [{"field": f"itens[{i}].produtoId", "issue": "Inexistente ou inativo"}])

        estoque = _estoque_travado(db, unidade_id, Produto_id)
        disponivel = estoque.quantidade if estoque else 0

        if quantidade > disponivel:
            faltas.append({"field": f"itens[{i}].quantidade", "issue": f"Disponível: {disponivel}"})

        linhas.append((produto, estoque, quantidade))

    if faltas:
        raise AppError(409, "ESTOQUE_INSUFICIENTE",
                       "Não há quantidade suficiente para um ou mais itens.", faltas)

    # Montar o pedido, baixar o estoque e calcular o total
    pedido = Pedido(usuario_id=usuario.id, unidade_id=unidade_id, canal_pedido=canal,
                    total=Decimal("0.00"), forma_pagamento=forma_pagamento)

    total = Decimal("0.00")

    for produto, estoque, quantidade in linhas:
        estoque.quantidade -= quantidade

        pedido.itens.append(
            ItemPedido(produto_id=produto.id, quantidade=quantidade,
                       preco_unitario=produto.preco)
        )

        total += produto.preco * quantidade

    pedido.total = total

    db.add(pedido)
    db.flush() # Para gerar o id do pedido sem finalizar a transação.
    registrar(db, usuario.id, "PEDIDO_CRIADO", "pedido", pedido.id,
              {"canalPedido": canal.value, "unidadeId": unidade_id, "total": str(total)})

    db.commit()
    db.refresh(pedido)

    return pedido


def obter_pedido(db: Session, usuario: Usuario, pedido_id: int) -> Pedido:
    pedido = db.get(Pedido, pedido_id)
    # Aqui o clinete só enxerga o próprio pedido.
    if not pedido or (usuario.perfil == Perfil.CLIENTE and pedido.usuario_id != usuario.id):
        raise AppError(404, "PEDIDO_NAO_ENCONTRADO", "Pedido não encontrado.")
    return pedido

def listar_pedidos(db: Session, usuario: Usuario, canal: CanalPedido | None,
                   status: StatusPedido | None, unidade_id: int | None,
                   page: int, limit: int) -> list[Pedido]:
    q = db.query(Pedido)
    if usuario.perfil == Perfil.CLIENTE:
        q = q.filter(Pedido.usuario_id == usuario.id)
    if canal:
        q = q.filter(Pedido.canal_pedido == canal)
    if status:
        q = q.filter(Pedido.status == status)
    if unidade_id:
        q = q.filter(Pedido.unidade_id == unidade_id)
    return q.order_by(Pedido.id.desc()).offset((page-1) * limit).limit(limit).all()

def alterar_status(db: Session, usuario: Usuario, pedido_id: int,
                   novo: StatusPedido) -> Pedido:
    pedido = db.get(Pedido, pedido_id)
    if not pedido:
        raise AppError(404, "PEDIDO_NAO_ENCONTRADO", "Pedido não encontrado.")

    if novo not in TRANSICOES[pedido.status]:
        raise AppError(409, "TRANSICAO_INVALIDA",
                       f"Não é possível mudar de {pedido.status.value} para {novo.value}.")

    if novo == StatusPedido.CANCELADO:      # devolve o que foi reservado
        for item in pedido.itens:
            estoque = _estoque_travado(db, pedido.unidade_id, item.produto_id)
            if estoque:
                estoque.quantidade += item.quantidade

    registrar(db, usuario.id,
              "PEDIDO_CANCELADO" if novo == StatusPedido.CANCELADO else "STATUS_ALTERADO",
              "pedido", pedido.id, {"de": pedido.status.value, "para": novo.value})

    pedido.status = novo
    db.commit()
    db.refresh(pedido)
    return pedido

def pagar_pedido(db: Session, usuario: Usuario, pedido_id: int,
                 simulacao: str) -> tuple[Pagamento, Pedido]:
    pedido = obter_pedido(db, usuario, pedido_id)

    if pedido.status != StatusPedido.AGUARDANDO_PAGAMENTO:
        raise AppError(409, "PEDIDO_NAO_AGUARDA_PAGAMENTO",
                       f"O pedido está em {pedido.status.value} e não aceita pagamento.")

    try:
        resposta = solicitar_pagamento(pedido.id, pedido.total, pedido.forma_pagamento, simulacao)
    except GatewayIndisponivel:
        # o pedido não muda, mas o incidente fica registrado
        registrar(db, usuario.id, "GATEWAY_INDISPONIVEL", "pedido", pedido.id)
        db.commit()
        raise AppError(503, "GATEWAY_INDISPONIVEL",
                       "Serviço de pagamento indisponível. Tente novamente em instantes.")

    aprovado = resposta["status"] == "APPROVED"
    pagamento = Pagamento(
        pedido_id=pedido.id,
        status=StatusPagamento.APROVADO if aprovado else StatusPagamento.RECUSADO,
        valor=pedido.total,
        forma_pagamento=pedido.forma_pagamento,
        codigo_transacao=resposta["transactionId"],
        resposta_gateway=resposta,
    )
    if aprovado:
        pedido.status = StatusPedido.PAGO

    db.add(pagamento)
    db.flush()
    registrar(db, usuario.id,
              "PAGAMENTO_APROVADO" if aprovado else "PAGAMENTO_RECUSADO",
              "pagamento", pagamento.id,
              {"pedidoId": pedido.id, "valor": str(pedido.total)})
    db.commit()
    db.refresh(pagamento)
    db.refresh(pedido)
    return pagamento, pedido