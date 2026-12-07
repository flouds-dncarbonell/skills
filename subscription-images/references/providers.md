# Provedores de imagem por assinatura no 9router

Instalação verificada em 6 de dezembro de 2026, 9router 0.5.128. O acesso é o demonstrado pelas contas conectadas nesta máquina, não uma garantia para qualquer plano ou conta.

| Escolha | Modelo padrão do helper | Autenticação | Estado |
|---|---|---|---|
| Gemini / Nano Banana | `ag/gemini-3.1-flash-image` | OAuth Antigravity da conta Google | Geração e edição com referência confirmadas |
| ChatGPT / Codex | `cx/gpt-image-2.5` | OAuth Codex da conta ChatGPT | Geração e edição com referência confirmadas |

Os dois caminhos usam `POST /v1/images/generations` do 9router. O endpoint interno equivalente é `/api/v1/images/generations`. Não é necessário passar uma chave da API Gemini nem da plataforma OpenAI. O roteador seleciona uma conta conectada do provedor escolhido; não há troca entre Gemini e Codex no helper.

## Teste real de geração

Prompt comum: “Uma xícara de cerâmica violeta sobre uma mesa branca, fotografia de produto, luz suave, sem texto nem logotipo.”

- Gemini: sucesso em 9,3 s; JPEG de 1024 × 1024. A imagem foi aberta e conferida: xícara violeta sobre mesa clara, luz suave, sem texto nem marca.
- Codex: sucesso em 18,4 s, qualidade `low`, tamanho `auto`; PNG de 1536 × 1024. A imagem foi aberta e conferida com os mesmos critérios.

Arquivos e metadados da validação local:

```text
output/imagegen/assinatura-gemini-teste-v1.jpg
output/imagegen/assinatura-codex-teste-v1.png
```

## Teste real de referência/edição

Cada imagem acima foi enviada ao mesmo provedor com o pedido de mudar somente a cor da xícara para azul cobalto, preservando câmera, fundo, forma e luz. Gemini respondeu em 10,8 s (JPEG); Codex em 19,4 s (PNG, qualidade low). As duas imagens foram abertas: ambas mudaram a xícara para azul e conservaram a composição e o fundo de modo visualmente consistente. Isso valida o envio da referência e uma edição simples; não garante preservação exata de pixels nem de identidade em outras cenas.

```text
output/imagegen/assinatura-gemini-edicao-v1.jpg
output/imagegen/assinatura-codex-edicao-v1.png
```

## O que cada integração aceita

**Antigravity:** o adaptador de imagem encaminha prompt, proporção e referências em base64 ao executor OAuth. Modelo padrão `gemini-3.1-flash-image`; o nome de marketing Nano Banana não identifica sozinho uma versão. Não afirme que esse acesso inclui Nano Banana Pro ou qualquer modelo não testado. A resposta pode ser JPEG apesar da extensão `.png` pedida; o helper corrige a extensão pelo conteúdo.

**Codex:** a versão instalada registra modelos `gpt-image-2.5`, `gpt-image-2.5-flare`, `gpt-image-2.5-sunburst`, `gpt-image-2.6-flare` e `gpt-image-2.6-sunburst`. Somente o modelo padrão foi validado nesta skill. A existência dos demais não comprova acesso.

O roteador usa o endpoint de imagens da assinatura para uma imagem PNG, `size: auto`, fundo opaco/auto e qualidade auto/low/medium/high. Referências vão para o endpoint de edição. Tamanho explícito ou outros parâmetros podem selecionar a ferramenta de imagem via Responses e mudar o modelo intermediário; esse caminho não foi validado. O roteador exclui planos ChatGPT Free dessa integração.

## Cotas e diagnóstico

- O `gen-image` antigo em `~/.local/bin/gen-image` usa `GEMINI_API_KEY` e API com cobrança própria; não é este caminho de assinatura.
- A cota pode ser separada da usada por texto. Uma resposta do painel com `total: 1000` é escala normalizada, não 1.000 tokens nem 1.000 imagens.
- `/v1/models` de texto pode omitir modelos de imagem. Consulte o adaptador/registro de imagens quando investigar disponibilidade, e confirme o acesso com uma geração autorizada.
- `401/403`: verificar conexão e direito de uso; `404`: pode ser modelo indisponível, mesmo listado; `429`: cota/limite; timeout não confirma cancelamento do trabalho no provedor.
- Não repetir automaticamente uma geração com falha ou timeout, nem contornar a falta de cota usando API paga. Informe qual provedor falhou e mantenha o registro de metadados.
- Metadados registram o modelo solicitado ao roteador. Quando o endpoint não informa o identificador efetivamente servido, não invente esse dado.

Para obter o estado atual sem consumir geração:

```bash
python3 ~/.codex/skills/subscription-images/scripts/subscription_images.py status
```
