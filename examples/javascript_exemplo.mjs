// Exemplo de integração com o Consulta CNPJ IA (API REST + MCP).
// Node 18+ (fetch nativo). Uso:
//   export CONSULTA_CNPJ_API_KEY="SUA_CHAVE_AQUI"
//   node examples/javascript_exemplo.mjs [cnpj]
//
// Conta Free (100 créditos/mês) ou Profissional (R$ 99,90/mês, 30.000
// CNPJs/mês) em https://consulta-cnpj-ia.com.br/#plano
// Guia para agentes: https://consulta-cnpj-ia.com.br/llms.txt

const BASE = "https://consulta-cnpj-ia.com.br";
const API_KEY = process.env.CONSULTA_CNPJ_API_KEY ?? "SUA_CHAVE_AQUI";
const cnpj = process.argv[2] ?? "00000000000191"; // apenas formato

async function chamar(metodo, caminho, corpo) {
  const resp = await fetch(BASE + caminho, {
    method: metodo,
    headers: {
      Authorization: `Bearer ${API_KEY}`,
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: corpo ? JSON.stringify(corpo) : undefined,
  });
  const dados = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    // 401 = chave ausente/inválida; 402 = créditos do Free esgotados
    // (o corpo traz a oferta de upgrade e a data de renovação).
    throw new Error(`HTTP ${resp.status} em ${caminho}: ${JSON.stringify(dados)}`);
  }
  return dados;
}

console.log("== API REST: dossiê da empresa ==");
const dossie = await chamar("GET", `/v1/cnpj/${cnpj}`);
console.log(JSON.stringify(dossie, null, 2).slice(0, 2000));

console.log("\n== MCP: consultar_cnpj ==");
const resultado = await chamar("POST", "/mcp", {
  jsonrpc: "2.0",
  id: 1,
  method: "tools/call",
  params: { name: "consultar_cnpj", arguments: { cnpj } },
});
console.log(JSON.stringify(resultado, null, 2).slice(0, 2000));
