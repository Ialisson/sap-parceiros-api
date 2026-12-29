"""Modo de demonstração: simula o SAP com dados fictícios."""

import re

import httpx

PARCEIROS = [
    ("1000001", "Comercial Recife Ltda", "2", "Av. Boa Viagem, 100", "Recife"),
    ("1000002", "Indústria do Cabo S.A.", "2", "Rodovia PE-60, km 5", "Cabo de Santo Agostinho"),
    ("1000003", "Maria Exemplo", "1", "Rua das Flores, 25", "Olinda"),
]


def _item(codigo, nome, categoria, rua, cidade):
    return {
        "BusinessPartner": codigo,
        "BusinessPartnerFullName": nome,
        "BusinessPartnerCategory": categoria,
        "to_BusinessPartnerAddress": {
            "results": [{"StreetName": rua, "CityName": cidade, "Country": "BR", "PostalCode": ""}]
        },
    }


def _responder(requisicao: httpx.Request) -> httpx.Response:
    codigo = re.search(r"A_BusinessPartner\('(\w+)'\)", requisicao.url.path)
    if codigo:
        for parceiro in PARCEIROS:
            if parceiro[0] == codigo.group(1):
                return httpx.Response(200, json={"d": _item(*parceiro)})
        return httpx.Response(404)

    parametros = requisicao.url.params
    itens = [_item(*p) for p in PARCEIROS]
    filtro = re.search(r"substringof\('(.*)',", parametros.get("$filter", ""))
    if filtro:
        termo = filtro.group(1).replace("''", "'").lower()
        itens = [i for i in itens if termo in i["BusinessPartnerFullName"].lower()]
    pular = int(parametros.get("$skip", 0))
    limite = int(parametros.get("$top", 10))
    return httpx.Response(200, json={"d": {"results": itens[pular : pular + limite]}})


def transporte_demo() -> httpx.MockTransport:
    return httpx.MockTransport(_responder)
