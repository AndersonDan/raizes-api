# api/routers/estoque.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import exigir_perfil
from app.api.schemas import EstoqueOut, MovimentacaoIn
from app.application.catalogo_service import listar_estoque, movimentar_estoque
from app.domain.enums import Perfil
from app.domain.models import Estoque, Usuario
from app.infrastructure.database import get_db

router = APIRouter(prefix="/estoque", tags=["Estoque"])
gestores = exigir_perfil(Perfil.GERENTE, Perfil.ADMIN)

def _saida(e: Estoque) -> EstoqueOut:
    return EstoqueOut(unidadeId=e.unidade_id, produtoId=e.produto_id,
                      produto=e.produto.nome, quantidade=e.quantidade)

@router.post("/movimentacoes", response_model=EstoqueOut)
def movimentar(dados: MovimentacaoIn, db: Session = Depends(get_db),
               usuario: Usuario = Depends(gestores)):
    est = movimentar_estoque(db, usuario.id, dados.unidadeId, dados.produtoId,
                             dados.tipo, dados.quantidade)
    return _saida(est)

@router.get("/unidades/{unidade_id}", response_model=list[EstoqueOut])
def consultar(unidade_id: int, db: Session = Depends(get_db),
              _: Usuario = Depends(gestores)):
    return [_saida(e) for e in listar_estoque(db, unidade_id)]