"""Cliente da API OData de Parceiros de Negócio (API_BUSINESS_PARTNER) do SAP S/4HANA."""

import os
import time

import httpx

from app.demo import transporte_demo

URL_SANDBOX = (
    "https://sandbox.api.sap.com/s4hanacloud/sap/opu/odata/sap/API_BUSINESS_PARTNER"
)
TEMPO_CACHE = 60  # segundos


class ErroSAP(Exception):
    """Falha na comunicação com o SAP."""


class NaoEncontrado(Exception):
    """Parceiro inexistente."""


class ClienteSAP:
    def __init__(self, chave: str | None = None, transporte: httpx.BaseTransport | None = None):
        chave = chave or os.getenv("SAP_API_KEY")
        # Sem chave e sem transporte informado, usa dados fictícios
        self.modo_demo = not chave and transporte is None
        if self.modo_demo:
            transporte = transporte_demo()
        self._http = httpx.Client(
            base_url=URL_SANDBOX,
            headers={"APIKey": chave or "demo", "Accept": "application/json"},
            timeout=10,
            transport=transporte,
        )
        self._cache: dict[str, tuple[float, dict]] = {}

    def _buscar(self, caminho: str, parametros: dict) -> dict:
        chave = f"{caminho}?{sorted(parametros.items())}"
        salvo = self._cache.get(chave)
        if salvo and time.monotonic() - salvo[0] < TEMPO_CACHE:
            return salvo[1]

        try:
            resposta = self._http.get(caminho, params={**parametros, "$format": "json"})
            if resposta.status_code == 404:
                raise NaoEncontrado()
            resposta.raise_for_status()
            dados = resposta.json()["d"]
        except httpx.TimeoutException as erro:
            raise ErroSAP("O SAP demorou demais para responder.") from erro
        except (httpx.HTTPError, ValueError, KeyError) as erro:
            raise ErroSAP("Não foi possível consultar o SAP.") from erro

        self._cache[chave] = (time.monotonic(), dados)
        return dados

    def listar(self, nome: str | None, limite: int, pular: int) -> list[dict]:
        parametros = {"$top": limite, "$skip": pular}
        if nome:
            # Em OData, a aspa simples é escapada duplicando-a
            seguro = nome.replace("'", "''")
            parametros["$filter"] = f"substringof('{seguro}',BusinessPartnerFullName) eq true"
        dados = self._buscar("/A_BusinessPartner", parametros)
        return [_para_parceiro(item) for item in dados["results"]]

    def obter(self, codigo: str) -> dict:
        dados = self._buscar(
            f"/A_BusinessPartner('{codigo}')", {"$expand": "to_BusinessPartnerAddress"}
        )
        parceiro = _para_parceiro(dados)
        enderecos = dados.get("to_BusinessPartnerAddress", {}).get("results", [])
        parceiro["enderecos"] = [
            {
                "rua": e.get("StreetName", ""),
                "cidade": e.get("CityName", ""),
                "pais": e.get("Country", ""),
                "cep": e.get("PostalCode", ""),
            }
            for e in enderecos
        ]
        return parceiro


def _para_parceiro(item: dict) -> dict:
    """Converte os nomes de campos do SAP para um formato mais legível."""
    categorias = {"1": "Pessoa", "2": "Organização", "3": "Grupo"}
    return {
        "codigo": item["BusinessPartner"],
        "nome": item.get("BusinessPartnerFullName", ""),
        "categoria": categorias.get(item.get("BusinessPartnerCategory"), "Desconhecida"),
    }
