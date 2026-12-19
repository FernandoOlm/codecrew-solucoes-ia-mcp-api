#!/usr/bin/env python3
"""Exemplo de integração com o Consulta CNPJ IA (API REST + MCP).

Só biblioteca padrão. Uso:
    export CONSULTA_CNPJ_API_KEY="SUA_CHAVE_AQUI"
    python3 examples/python_exemplo.py [cnpj]

Conta Free (100 créditos/mês) ou Profissional (R$ 99,90/mês, 30.000
CNPJs/mês) em https://consulta-cnpj-ia.com.br/#plano
Guia para agentes: https://consulta-cnpj-ia.com.br/llms.txt
"""

import json
import os
import sys
import urllib.error
import urllib.request

BASE = "https://consulta-cnpj-ia.com.br"
API_KEY = os.environ.get("CONSULTA_CNPJ_API_KEY", "SUA_CHAVE_AQUI")


def chamar(metodo: str, caminho: str, corpo: dict | None = None) -> dict:
    dados = json.dumps(corpo).encode() if corpo is not None else None
    req = urllib.request.Request(
        BASE + caminho,
        data=dados,
        method=metodo,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as erro:
        # 401 = chave ausente/inválida; 402 = créditos do Free esgotados
        # (o corpo traz a oferta de upgrade e a data de renovação).
        detalhe = erro.read().decode("utf-8", "replace")
        raise SystemExit(f"HTTP {erro.code} em {caminho}: {detalhe}") from erro


def main() -> None:
    cnpj = sys.argv[1] if len(sys.argv) > 1 else "00000000000191"  # formato

    print("== API REST: dossiê da empresa ==")
    dossie = chamar("GET", f"/v1/cnpj/{cnpj}")
    print(json.dumps(dossie, ensure_ascii=False, indent=2)[:2000])

    print("\n== MCP: consultar_cnpj ==")
    resultado = chamar(
        "POST",
        "/mcp",
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": "consultar_cnpj", "arguments": {"cnpj": cnpj}},
        },
    )
    print(json.dumps(resultado, ensure_ascii=False, indent=2)[:2000])


if __name__ == "__main__":
    main()
