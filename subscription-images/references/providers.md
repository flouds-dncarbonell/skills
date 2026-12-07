# Provedores de imagem por assinatura no 9router

Instalação verificada em 6 de dezembro de 2026, 9router 0.5.128. O acesso é o demonstrado pelas contas conectadas nesta máquina, não uma garantia para qualquer plano ou conta.

| Escolha | Modelo padrão do helper | Autenticação | Estado |
|---|---|---|---|
| Gemini / Nano Banana 2.1 | `ag/gemini-nano-banana-2.1` | OAuth Antigravity da conta Google | Modelo atual documentado; provedor retornou 404 após correção do adaptador |
| ChatGPT / Codex | `cx/gpt-image-2.6-sunburst` | OAuth Codex da conta ChatGPT | Geração com referência confirmada |

Os dois caminhos usam `POST /v1/images/generations` do 9router. O endpoint interno equivalente é `/api/v1/images/generations`. Não é necessário passar uma chave da API Gemini nem da plataforma OpenAI. O roteador seleciona uma conta conectada do provedor escolhido; não há troca entre Gemini e Codex no helper.

## Versões atuais e validação mais recente

As páginas oficiais consultadas em 6 de dezembro de 2026 documentam [Nano Banana 2.1](https://ai.google.dev/gemini-api/docs/image-generation), identificador `gemini-nano-banana-2.1`, e [GPT Image 2.6 Sunburst/Flare](https://developers.openai.com/api/docs/guides/image-generation). São os novos padrões de versão; não houve downgrade automático.

- **GPT Image 2.6 Sunburst:** gerou um mascote inspirado na logo Flouds, com referência PNG e o mesmo prompt utilizado no 2.5. Sucesso em 25,3 s; PNG de 1254 × 1254. A imagem foi aberta e conferida: o F angular forma o corpo do personagem, com textura de papel, membros e rosto. Saída local `output/imagegen/mascote-flouds/mascote-codex-2.6-sunburst-v1.png`.
- **GPT Image 2.6 Flare:** opção documentada e registrada no roteador, selecionável com `--model cx/gpt-image-2.6-flare`; acesso não testado por esta skill. O padrão Sunburst atende à geração e à edição com referência.
- **Nano Banana 2.1:** o 9router 0.5.128 original substitui nomes sem `image` por `gemini-3.1-flash-image` e não aplica o envelope nativo de imagem ao nome novo. A instalação local recebeu duas correções mínimas: reconhecer `nano-banana` no adaptador de imagens e na classificação do executor Antigravity. Após essas correções, a chamada com referência e prompt do mascote retornou **404 NOT_FOUND**. Isso não prova ausência na assinatura Gemini do aplicativo; prova que essa conexão Antigravity não o serviu nesta tentativa. Não migrar para API paga nem para o modelo antigo.
- As correções locais são substituídas por uma reinstalação do npm. O helper verifica os dois pontos antes de chamar o modelo 2.1 e bloqueia builds não reconhecidos. Não modifica o roteador automaticamente. Em uma nova versão, revise a verificação e o adaptador com base no código instalado.

Os testes anteriores abaixo são histórico das versões antigas, mantidos para distinguir o que funciona do que é mais novo. Para pedir explicitamente o modelo Gemini antigo já validado, use `--model ag/gemini-3.1-flash-image`.

## Histórico de geração com modelos anteriores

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

**Antigravity:** o adaptador de imagem encaminha prompt, proporção e referências em base64 ao executor OAuth. O modelo antigo `gemini-3.1-flash-image` segue disponível quando explicitamente escolhido. O nome Nano Banana não identifica sozinho uma versão. Não afirme acesso a Nano Banana Pro ou outro modelo não testado. A resposta pode ser JPEG apesar da extensão `.png` pedida; o helper corrige a extensão pelo conteúdo.

**Codex:** a versão instalada registra modelos `gpt-image-2.5`, `gpt-image-2.5-flare`, `gpt-image-2.5-sunburst`, `gpt-image-2.6-flare` e `gpt-image-2.6-sunburst`. Foram validados `gpt-image-2.5` e `gpt-image-2.6-sunburst`. A existência dos demais não comprova acesso.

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
