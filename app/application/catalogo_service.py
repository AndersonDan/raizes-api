from sqlalchemy.orm import Session
from app.domain.exceptions import AppError
from app.domain.models import Estoque, Produto, Unidade
from app.application.auditoria_service import registrar

def obter_unidade(db: Session, unidade_id: int) -> Unidade:
    unidade = db.get(Unidade, unidade_id)
    if not unidade:
        raise AppError(404, "UNIDADE_NAO_ENCONTRADA", "Unindade não encontrada.")
    return unidade

def cardapio_da_unidade(db: Session, unidade_id: int) -> list[Produto]:
    obter_unidade(db, unidade_id)
    return (
        db.query(Produto)
        .join(Estoque, Estoque.produto_id == Produto.id)
        .filter(Estoque.unidade_id == unidade_id,
                Estoque.quantidade > 0,
                Produto.ativo == True)
        .order_by(Produto.nome)
        .all()
    )

def criar_produto(db: Session, nome: str, preco, sazonal: bool) -> Produto:
    produto = Produto(nome=nome, preco = preco, sazonal=sazonal)
    db.add(produto)
    db.commit()
    db.refresh(produto)
    return produto

def listar_estoque(db: Session, unidade_id: int) -> list[Estoque]:
    obter_unidade(db, unidade_id)
    return db.query(Estoque).filter(Estoque.unidade_id == unidade_id).all()

def movimentar_estoque(db: Session, usuario_id: int, unidade_id: int, produto_id: int,
                       tipo: str, quantidade: int) -> Estoque:
    obter_unidade(db, unidade_id)
    if not db.get(Produto, produto_id):
        raise AppError(404, "PRODUTO_NAO_ENCONTRADO", "Produto não encontrado.")

    estoque = (db.query(Estoque)
               .filter(Estoque.unidade_id == unidade_id, Estoque.produto_id == produto_id)
               .first())

    if tipo == "ENTRADA":
        if estoque is None:
            estoque = Estoque(unidade_id=unidade_id, produto_id=produto_id, quantidade=0)
            db.add(estoque)
        estoque.quantidade += quantidade
    else:  # SAIDA
        saldo = estoque.quantidade if estoque else 0
        if quantidade > saldo:
            raise AppError(409, "ESTOQUE_INSUFICIENTE",
                           "Saída maior que o saldo disponível.",
                           [{"field": "quantidade", "issue": f"Disponível: {saldo}"}])
        estoque.quantidade -= quantidade

    db.flush()
    registrar(db, usuario_id, f"ESTOQUE_{tipo}", "estoque", estoque.id,
              {"unidadeId": unidade_id, "produtoId": produto_id, "quantidade": quantidade})
    db.commit()
    db.refresh(estoque)
    return estoque