from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import exigir_perfil
from app.api.schemas import ProdutoCreate, ProdutoOut
from app.application.catalogo_service import criar_produto
from app.domain.enums import Perfil
from app.domain.models import Produto, Usuario
from app.infrastructure.database import get_db

router = APIRouter(prefix="/produtos", tags=["Produtos"])

@router.get("", response_model=list[ProdutoOut])
def listar(page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100),
           db: Session = Depends(get_db)):
    return db.query(Produto).order_by(Produto.id).offset((page - 1) * limit).limit(limit).all()

@router.post("", response_model=ProdutoOut, status_code=201)
def criar(dados: ProdutoCreate, db: Session = Depends(get_db),
          _: Usuario = Depends(exigir_perfil(Perfil.GERENTE, Perfil.ADMIN))):
    return criar_produto(db, dados.nome, dados.preco, dados.sazonal)