"""API REST que consulta Parceiros de Negócio no SAP."""

from functools import lru_cache

from fastapi import Depends, FastAPI, Path, Query, Request
from fastapi.responses import JSONResponse

from app.sap import ClienteSAP, ErroSAP, NaoEncontrado

app = FastAPI(
    title="Consulta de Parceiros de Negócio SAP",
    description="Projeto de estudo: integração com a API OData do SAP S/4HANA.",
    version="0.1.0",
)


@lru_cache
def obter_cliente() -> ClienteSAP:
    return ClienteSAP()


@app.exception_handler(ErroSAP)
def tratar_erro_sap(_: Request, erro: ErroSAP):
    return JSONResponse(status_code=502, content={"erro": str(erro)})


@app.exception_handler(NaoEncontrado)
def tratar_nao_encontrado(_: Request, __: NaoEncontrado):
    return JSONResponse(status_code=404, content={"erro": "Parceiro não encontrado."})


@app.get("/saude")
def saude(cliente: ClienteSAP = Depends(obter_cliente)):
    return {"status": "ok", "modo": "demonstracao" if cliente.modo_demo else "sandbox"}


@app.get("/parceiros")
def listar_parceiros(
    nome: str | None = Query(None, max_length=80),
    limite: int = Query(10, ge=1, le=50),
    pular: int = Query(0, ge=0),
    cliente: ClienteSAP = Depends(obter_cliente),
):
    return cliente.listar(nome, limite, pular)


@app.get("/parceiros/{codigo}")
def obter_parceiro(
    codigo: str = Path(pattern=r"^[A-Za-z0-9]{1,10}$"),
    cliente: ClienteSAP = Depends(obter_cliente),
):
    return cliente.obter(codigo)
