# Consulta de Parceiros de Negócio SAP

Projeto de estudo em Python (FastAPI) para aprender como sistemas externos se integram
ao SAP S/4HANA pela API OData `API_BUSINESS_PARTNER`.

## O que faz

| Rota | Descrição |
|---|---|
| `GET /parceiros` | Lista parceiros, com filtro por nome e paginação |
| `GET /parceiros/{codigo}` | Detalhe com endereços |
| `GET /saude` | Status e modo em uso |

```
Cliente -> FastAPI -> cache (60 s) -> API OData do SAP
```

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Abra http://localhost:8000/docs.

Sem chave, a API roda em **modo de demonstração**, com dados fictícios.
Para usar o sandbox da SAP, pegue sua chave em https://api.sap.com e defina:

```bash
export SAP_API_KEY="sua-chave"  # Windows PowerShell: $env:SAP_API_KEY="sua-chave"
```

## Testes

```bash
pytest
```

## Conceitos praticados

- Consumo de OData (`$filter`, `$top`, `$skip`, `$expand`)
- Tratamento de falhas e timeout
- Cache em memória
- Testes com o SAP simulado
