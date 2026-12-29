import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app, obter_cliente
from app.sap import ClienteSAP


@pytest.fixture
def api(monkeypatch):
    monkeypatch.delenv("SAP_API_KEY", raising=False)
    obter_cliente.cache_clear()
    app.dependency_overrides.clear()
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_lista_e_filtra(api):
    assert len(api.get("/parceiros").json()) == 3
    assert api.get("/parceiros", params={"nome": "recife"}).json()[0]["codigo"] == "1000001"


def test_detalhe_com_endereco(api):
    assert api.get("/parceiros/1000003").json()["enderecos"][0]["cidade"] == "Olinda"


def test_nao_encontrado(api):
    assert api.get("/parceiros/999").status_code == 404


def test_limite_invalido(api):
    assert api.get("/parceiros", params={"limite": 500}).status_code == 422


@pytest.mark.parametrize("falha", [httpx.ConnectTimeout("x"), httpx.ConnectError("x")])
def test_falha_do_sap(api, falha):
    def quebrar(_):
        raise falha

    cliente = ClienteSAP(transporte=httpx.MockTransport(quebrar))
    app.dependency_overrides[obter_cliente] = lambda: cliente
    assert api.get("/parceiros").status_code == 502
