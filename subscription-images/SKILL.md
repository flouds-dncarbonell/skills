---
name: subscription-images
description: Opção padrão e prioritária para gerar ou editar imagens bitmap, com ou sem referências, pelas assinaturas Gemini/Antigravity ou ChatGPT/Codex via 9router. Use antes de skills com API paga, preservando o provedor pedido e a direção visual do projeto.
---

# Imagens pela assinatura

## Prioridade de uso

Use esta skill como transporte padrão para geração e edição de imagens, inclusive quando outra skill fornecer personagens, identidade ou direção visual. Reaproveite essas regras no prompt e faça a chamada pela assinatura. Preserve o provedor/modelo escolhido pelo usuário; sem escolha, use Gemini/Antigravity. API com cobrança separada só entra por pedido ou autorização explícita. Erro ou falta de cota não autoriza essa troca. Esta preferência não se aplica a tarefas que pedem SVG, vetor ou desenho em código.

Use `scripts/subscription_images.py`, relativo a esta skill, para chamar exclusivamente o 9router local. O helper usa a conta OAuth já conectada. Não lê `GEMINI_API_KEY` nem `OPENAI_API_KEY`, não troca para API paga nem para outro provedor automaticamente.

O pedido de gerar imagens autoriza consumir a cota do provedor escolhido, dentro da quantidade pedida. Assinatura não significa geração ilimitada. Se não houver acesso ou a cota acabar, informe o erro; após timeout, repetir pode consumir cota novamente. Não estime preço a partir da escala de cota 0–1000 do roteador.

## Escolher o caminho

- **Nano Banana / assinatura Gemini:** `--provider gemini`, pelo Antigravity, modelo padrão `ag/gemini-3.1-flash-image`.
- **Assinatura ChatGPT/Codex:** `--provider codex`, modelo padrão `cx/gpt-image-2.5`.
- Preserve o provedor pedido. Sem escolha explícita, use Gemini para esta skill. Não altere modelos de texto, combos ou fallback do Codex/Claude.
- Leia [estado verificado e limites](references/providers.md) para responder sobre acesso e capacidades. `status` verifica as conexões sem gerar. Presença no catálogo não comprova acesso; `/v1/models` pode omitir modelos exclusivos de imagem.

```bash
python3 ~/.codex/skills/subscription-images/scripts/subscription_images.py status

python3 ~/.codex/skills/subscription-images/scripts/subscription_images.py generate \
  --provider gemini --prompt-file /caminho/prompt.txt \
  --out /caminho/imagem-v1.png --aspect 16:9

python3 ~/.codex/skills/subscription-images/scripts/subscription_images.py generate \
  --provider codex --prompt 'Uma fotografia de uma xícara de cerâmica' \
  --out /caminho/xicara-v1.png --quality low
```

## Referências e edição

Acrescente `--reference /caminho/imagem.png`; repita para múltiplas referências. Diga no prompt se é alvo de edição, identidade, estilo ou composição. Em edição, explicite o que muda e o que permanece. PNG, JPEG e WebP; até 10 referências e 20 MiB no total. O helper não oferece máscara de edição regional.

`--aspect` é opção do Gemini. No Codex, `--size auto` preserva o caminho direto de assinatura; a proporção pode ser descrita no prompt. Tamanho explícito pode fazer o roteador usar a ferramenta de imagem via Responses, com disponibilidade diferente. `--quality low|medium|high|auto` é opção do Codex. Não prometa resolução, transparência nem fidelidade que o arquivo não demonstrou.

`--model` permite outro modelo de imagem do mesmo provedor, sem modelos de texto nem combos. Verifique a disponibilidade antes. `--dry-run` valida parâmetros e referências sem autenticação nem chamada de rede.

## Entregar

1. Prepare um prompt fiel ao pedido e à identidade do projeto. Texto exato da imagem deve ser citado literalmente.
2. Escolha um destino versionado no projeto, ou `output/imagegen/` se não houver destino específico. O helper recusa sobrescrever imagem ou metadados.
3. Faça uma chamada por imagem pedida. Sem retries, batch ou fallback automático.
4. Abra o resultado com `view_image` e confira assunto, composição, texto e invariantes. Use o caminho retornado: a extensão salva acompanha o formato real.
5. Entregue o link, provedor/modelo e limitações visíveis. O `.metadata.json` ao lado registra prompt, parâmetros, tempo e SHA-256, sem credenciais nem base64 de referências.

Esta skill escolhe o transporte pela assinatura. Regras de marca, lotes e publicação pertencem ao pedido/projeto e continuam valendo.
