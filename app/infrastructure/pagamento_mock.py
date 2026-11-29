import uuid
from decimal import Decimal

class GatewayIndisponivel(Exception):
    pass

def solicitar_pagamento(pedido_id: int, valor: Decimal, forma: str, simulacao: str) -> dict:
    """Finge ser o provedor externo. Em produção, o provedor decide; aqui,
    o parâmetro 'simulação' escolhe o resultado para que os testes sejam previsíveis."""
    if simulacao == "FALHA":
        raise GatewayIndisponivel("Provedor de pagamento nào respondeu.")

    aprovado = simulacao == "APROVADO"
    return {
        "transactionId": f"MOCK-{uuid.uuid4().hex[:12].upper()}",
        "status": "APPROVED" if aprovado else "DECLINED",
        "amount": str(valor),
        "reason": None if aprovado else "Pagamento recusado pelo emissor (simulação)",
    }