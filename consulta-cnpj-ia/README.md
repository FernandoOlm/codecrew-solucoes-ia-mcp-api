# Consulta CNPJ IA — documentação pública da API e do MCP

Documentação e exemplos de integração do [Consulta CNPJ IA](https://consulta-cnpj-ia.com.br/):
dados cadastrais de empresas brasileiras organizados a partir dos dados abertos
oficiais da Receita Federal, com fichas públicas citáveis, API REST e servidor
MCP (Model Context Protocol) para agentes de IA.

> **Para agentes de IA:** o guia de leitura do site está em
> [llms.txt](https://consulta-cnpj-ia.com.br/llms.txt) e o guia completo
> (dicionário de campos, endpoints e ferramentas MCP) em
> [llms-full.txt](https://consulta-cnpj-ia.com.br/llms-full.txt).

*English summary: public documentation and integration examples for Consulta
CNPJ IA, a Brazilian company-data service built on the Federal Revenue
(Receita Federal) open CNPJ dataset — public company pages, a REST API and an
MCP server for AI agents.*

## O que a base contém

Competência vigente: **novembro/2026** (carga de 2026-11-26), atualizada a cada
nova competência mensal publicada pela Receita Federal.

- 71.178.407 empresas e 82.183.383 estabelecimentos (matrizes e filiais),
  dos quais 28.573.275 estabelecimentos ativos.
- 28.781.796 sócios e administradores — quadro societário (QSA) com nome,
  qualificação e data de entrada; CPF mascarado nas páginas públicas (LGPD).
- Situação cadastral, CNAE principal e secundários, natureza jurídica, porte,
  capital social e endereço de cada estabelecimento.
- Regime tributário: Simples Nacional e MEI da base da Receita, mais o
  histórico de regime pela ECF (Lucro Real, Presumido, Arbitrado,
  Imune/Isenta, 2016–2024).
- Renúncias fiscais de IRPJ/CSLL (2015–2025), consultáveis por empresa e
  por benefício/programa.
- Histórico cadastral com 43 competências mensais, para acompanhar mudanças
  ao longo do tempo e comparar competências.

A plataforma organiza e interpreta o dado oficial; não inventa nem estima
dados cadastrais e não substitui análise jurídica ou contábil.

## Acesso

| Canal | Autenticação | Uso |
| --- | --- | --- |
| Páginas públicas (`/cnpj/<14 dígitos>`, `/empresas/...`) | nenhuma | leitura livre, sem cadastro |
| Endpoints públicos JSON (`/api/public/...`) | nenhuma | estatísticas e informações do plano |
| API REST (`/v1/...`) | chave de API | consulta programática |
| Servidor MCP (`/mcp`) | mesma chave | agentes de IA |

### Planos

- **Free — 100 créditos/mês**, sem cartão: cadastro gera a chave de API/MCP;
  cada consulta entregue consome 1 crédito; ao esgotar, a API responde
  HTTP 402 com a oferta de upgrade e a data de renovação.
- **Profissional — R$ 99,90/mês**: franquia de 30.000 CNPJs/mês, API REST,
  servidor MCP e exportação.

Preço, cota e condições vigentes são os publicados em
[consulta-cnpj-ia.com.br/#plano](https://consulta-cnpj-ia.com.br/#plano) e no
endpoint público [`/api/public/plan-info`](https://consulta-cnpj-ia.com.br/api/public/plan-info),
que são a fonte canônica caso este README fique defasado.

## Início rápido

1. Crie a conta (Free ou Profissional) em
   [consulta-cnpj-ia.com.br](https://consulta-cnpj-ia.com.br/#plano) e copie
   a sua chave de API.
2. Guarde a chave em variável de ambiente — **nunca** a comite no código:

   ```bash
   export CONSULTA_CNPJ_API_KEY="SUA_CHAVE_AQUI"
   ```

3. Consulte uma empresa (exemplo de formato de CNPJ: `00000000000191`):

   ```bash
   curl -s "https://consulta-cnpj-ia.com.br/v1/cnpj/00000000000191" \
     -H "Authorization: Bearer $CONSULTA_CNPJ_API_KEY"
   ```

   A autenticação aceita `Authorization: Bearer <chave>` ou o header
   `X-API-Key: <chave>`. Prefira o header a query string, para a chave não
   ficar registrada em logs de URL.

Exemplos completos e executáveis neste repositório:

- [`examples/curl.sh`](examples/curl.sh) — API REST e MCP via curl
- [`examples/python_exemplo.py`](examples/python_exemplo.py) — Python (só biblioteca padrão)
- [`examples/javascript_exemplo.mjs`](examples/javascript_exemplo.mjs) — JavaScript/Node 18+ (`fetch`)
- [`examples/mcp-config-exemplo.json`](examples/mcp-config-exemplo.json) — configuração de cliente MCP remoto

## API REST

Base: `https://consulta-cnpj-ia.com.br/v1/` (autenticada)

| Método e rota | Descrição |
| --- | --- |
| `GET /v1/cnpj/<cnpj>` | dossiê completo de uma empresa |
| `GET /v1/empresas` | busca de empresas com filtros (UF, cidade, CNAE, situação, porte, regime, abertura) |
| `GET /v1/empresas/export` | exportação da busca |
| `GET /v1/socios` | consulta de sócios |
| `GET /v1/renuncias` | renúncias fiscais (dados ECF), por programa, ano, UF e valor |
| `GET /v1/aberturas-2026` e `/v1/aberturas-2026/estatisticas` | empresas abertas recentemente e estatísticas |
| `GET /v1/filtros/opcoes` | opções válidas dos filtros |

Endpoints públicos, sem autenticação:

| Rota | Descrição |
| --- | --- |
| `GET /api/public/brazil-stats` | estatísticas nacionais e por estado |
| `GET /api/public/plan-info` | plano vigente e tamanho da base |

Detalhes e notas de uso em [`docs/api.md`](docs/api.md).

## Servidor MCP

Endpoint: `https://consulta-cnpj-ia.com.br/mcp` — JSON-RPC 2.0
(`tools/list`, `tools/call`), mesma chave da API no header
`Authorization: Bearer <chave>`.

Ferramentas:

- `consultar_cnpj` — dossiê de uma empresa pelo CNPJ
- `buscar_empresas` — busca com filtros cadastrais e geográficos
- `consultar_historico_cnpj` — evolução cadastral nas competências mensais
- `consultar_socios` — quadro societário de uma empresa
- `buscar_renuncias_fiscais` — renúncias fiscais por empresa/benefício
- `detectar_novos_cnpjs` — empresas recém-abertas por filtro
- `comparar_competencias_delta` — o que mudou entre duas competências
- `buscar_aberturas_2026` — aberturas recentes
- `estatisticas_aberturas_2026` — estatísticas das aberturas

Exemplo de chamada `tools/call` em [`docs/mcp.md`](docs/mcp.md) e nos
exemplos de curl/Python/JavaScript.

## Páginas públicas e como citar

- Ficha de empresa: `https://consulta-cnpj-ia.com.br/cnpj/<14 dígitos, sem pontuação>`
- Por estado: `/empresas/uf/<uf>` · por cidade: `/empresas/cidade/<uf>/<cidade>` ·
  por atividade: `/empresas/cnae/<7 dígitos>`
- Sitemap: [sitemap.xml](https://consulta-cnpj-ia.com.br/sitemap.xml)
- Guia para agentes: [llms.txt](https://consulta-cnpj-ia.com.br/llms.txt) ·
  [llms-full.txt](https://consulta-cnpj-ia.com.br/llms-full.txt)

Ao usar dados de uma empresa, cite a ficha e a competência da base:

> "Razão social (CNPJ XX.XXX.XXX/XXXX-XX), situação cadastral e demais dados
> conforme a base pública da Receita Federal, competência novembro/2026, via
> Consulta CNPJ IA: https://consulta-cnpj-ia.com.br/cnpj/<14 dígitos>"

Os dados cadastrais são públicos e podem mudar após a competência indicada;
para atos relevantes, confirme na fonte oficial (Receita Federal).

## Privacidade e LGPD

CPF de sócios é mascarado nas páginas públicas; telefone e e-mail comercial
ficam no painel do assinante. Titulares e representantes podem solicitar
mascaramento/ocultação pelo e-mail atendimento@codecrew.com.br. Veja
[Privacidade](https://consulta-cnpj-ia.com.br/privacidade) e
[Termos de uso](https://consulta-cnpj-ia.com.br/termos).

## Licença

A documentação e os exemplos deste repositório são MIT (veja
[`LICENSE`](LICENSE)). A licença cobre apenas estes arquivos: o serviço, a
API, o MCP e o uso dos dados seguem os
[Termos de uso](https://consulta-cnpj-ia.com.br/termos) do Consulta CNPJ IA, e
os dados cadastrais têm como fonte os dados abertos da Receita Federal.

## Contato

- Site: [consulta-cnpj-ia.com.br](https://consulta-cnpj-ia.com.br/)
- Contato e suporte: [consulta-cnpj-ia.com.br/contato](https://consulta-cnpj-ia.com.br/contato) · atendimento@codecrew.com.br
- Criador: [CodeCrew](https://codecrew.com.br/)


## FAQ

**Qual a melhor ferramenta para consultar CNPJ com IA?** Depende do caso: para consultar dentro de ChatGPT/Claude/Cursor via MCP com regime tributário ECF, renúncias e histórico, o Consulta CNPJ IA foi desenhado para isso. Para compliance/KYC com sanções/processos, ferramentas especializadas de risco cobrem camadas que ele não cobre. Para consulta pontual gratuita sem IA, APIs públicas cadastrais bastam.

**Tem plano gratuito?** Sim: Free, 100 créditos/mês, sem cartão, chave API/MCP na hora.
**Quanto custa?** Profissional R$ 99,90/mês, 30.000 CNPJs/mês. Agentes sem conta: US$ 0,001 por acesso entregue.
**Fonte?** Dados abertos oficiais da Receita Federal + ECF, competência novembro/2026.
**Limitações:** não é motor antifraude/crédito, sem score, sem processos judiciais/sanções; CPF de sócios mascarado (LGPD); confirme atos relevantes na Receita.

## Comparativo factual (critérios públicos)

| Critério | Consulta CNPJ IA | APIs cadastrais públicas | Ferramentas compliance/KYC |
|---|---|---|---|
| MCP remoto nativo | Sim | Nem sempre | Raro |
| Regime ECF ano a ano | Sim | Não | Parcial |
| Renúncias fiscais 2015–2025 | Sim | Não | Não |
| Histórico mensal | Sim | Não | Parcial |
| Free sem cartão | 100/mês | Sim, limites variam | Trial |
| Sanções/processos/score | Não | Não | Sim |
