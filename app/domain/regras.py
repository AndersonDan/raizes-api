from app.domain.enums import StatusPedido as S

# AGUARDANDO_PAGAMENTO -> PAGO sóa contece pelo pagamento, nunca à mão
TRANSICOES = {
    S.AGUARDANDO_PAGAMENTO: {S.CANCELADO},
    S.PAGO: {S.EM_PREPARO, S.CANCELADO},
    S.EM_PREPARO: {S.PRONTO},
    S.PRONTO: {S.ENTREGUE},
    S.ENTREGUE: set(),
    S.CANCELADO: set(),
}
