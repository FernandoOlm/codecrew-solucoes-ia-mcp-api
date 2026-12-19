#!/usr/bin/env bash
# Exemplos de integração com o Consulta CNPJ IA (API REST + MCP).
#
# 1) Crie a conta (Free: 100 créditos/mês; Profissional: R$ 99,90/mês)
#    em https://consulta-cnpj-ia.com.br/#plano e copie a sua chave.
# 2) export CONSULTA_CNPJ_API_KEY="SUA_CHAVE_AQUI"
# 3) bash examples/curl.sh
set -euo pipefail

BASE="https://consulta-cnpj-ia.com.br"
: "${CONSULTA_CNPJ_API_KEY:?Defina CONSULTA_CNPJ_API_KEY com a sua chave (placeholder: SUA_CHAVE_AQUI)}"

# CNPJ de exemplo apenas para formato (14 dígitos, sem pontuação)
CNPJ="00000000000191"

echo "== Endpoint público (sem autenticação): plano e tamanho da base =="
curl -s "$BASE/api/public/plan-info"
echo

echo "== API REST: dossiê de uma empresa =="
curl -s "$BASE/v1/cnpj/$CNPJ" \
  -H "Authorization: Bearer $CONSULTA_CNPJ_API_KEY"
echo

echo "== API REST: busca de empresas com filtros =="
curl -s "$BASE/v1/empresas?uf=SC&cidade=Itajai" \
  -H "Authorization: Bearer $CONSULTA_CNPJ_API_KEY"
echo

echo "== API REST: renúncias fiscais (ECF) =="
curl -s "$BASE/v1/renuncias?uf=SC" \
  -H "X-API-Key: $CONSULTA_CNPJ_API_KEY"
echo

echo "== MCP: listar ferramentas (JSON-RPC 2.0) =="
curl -s "$BASE/mcp" \
  -H "Authorization: Bearer $CONSULTA_CNPJ_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
echo

echo "== MCP: consultar_cnpj =="
curl -s "$BASE/mcp" \
  -H "Authorization: Bearer $CONSULTA_CNPJ_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"jsonrpc\":\"2.0\",\"id\":2,\"method\":\"tools/call\",\"params\":{\"name\":\"consultar_cnpj\",\"arguments\":{\"cnpj\":\"$CNPJ\"}}}"
echo
