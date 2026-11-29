from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routers import auth, estoque, pagamentos, pedidos, produtos, unidades, usuarios, auditoria
from app.domain import models  # noqa: F401  (registra as tabelas)
from app.domain.exceptions import AppError
from app.infrastructure.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Raízes do Nordeste API", version="0.3.0")

for r in (auth, usuarios, unidades, produtos, estoque, pedidos, pagamentos, auditoria):
    app.include_router(r.router)


def _corpo_erro(request: Request, error: str, message: str, details: list) -> dict:
    return {
        "error": error,
        "message": message,
        "details": details,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "path": request.url.path,
    }


@app.exception_handler(AppError)
async def tratar_app_error(request: Request, exc: AppError):
    return JSONResponse(status_code=exc.status_code,
                        content=_corpo_erro(request, exc.error, exc.message, exc.details))


@app.exception_handler(RequestValidationError)
async def tratar_validacao(request: Request, exc: RequestValidationError):
    detalhes = [{"field": ".".join(str(p) for p in e["loc"][1:]), "issue": e["msg"]}
                for e in exc.errors()]
    return JSONResponse(status_code=422,
                        content=_corpo_erro(request, "ERRO_DE_VALIDACAO",
                                            "Dados da requisição inválidos.", detalhes))


@app.exception_handler(StarletteHTTPException)
async def tratar_http(request: Request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code,
                        content=_corpo_erro(request, f"HTTP_{exc.status_code}",
                                            str(exc.detail), []))


@app.get("/saude")
def saude():
    return {"status": "ok"}