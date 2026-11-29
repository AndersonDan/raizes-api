from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.schemas import ProdutoOut, UnidadeOut
from app.application.catalogo_service import cardapio_da_unidade
from app.domain.models import Unidade
from app.infrastructure.database import get_db

router = APIRouter(prefix="/unidades", tags=["Unidades"])

@router.get("", response_model=list[UnidadeOut])
def listar(page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100),
           db: Session = Depends(get_db)):
    return db.query(Unidade).order_by(Unidade.id).offset((page - 1) * limit).limit(limit).all()

@router.get("/{unidade_id}/cardapio", response_model=list[ProdutoOut])
def cardapio(unidade_id: int, db: Session = Depends(get_db)):
    return cardapio_da_unidade(db, unidade_id)