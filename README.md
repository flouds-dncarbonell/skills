# Skills pessoais

Skills pessoais para organizar trabalho em handoffs e gerar imagens pelas assinaturas conectadas ao 9router.

| Skill | Finalidade |
| --- | --- |
| [handoff](handoff/SKILL.md) | Planejar projetos em fatias, continuar a execução e registrar decisões, validações e commits. |
| [acompanhar-handoff](acompanhar-handoff/SKILL.md) | Acompanhar outra sessão do Claude Code pelo tmux, conferir entregas e continuar até o ponto combinado. |
| [subscription-images](subscription-images/SKILL.md) | Gerar e editar imagens pela assinatura Gemini/Antigravity ou ChatGPT/Codex via 9router local, sem chave de API com cobrança separada. |

## Instalação

Clone este repositório e copie as pastas para os diretórios de skills:

```bash
git clone https://github.com/flouds-dncarbonell/skills.git
mkdir -p ~/.codex/skills ~/.claude/skills
cp -R skills/handoff ~/.codex/skills/
cp -R skills/acompanhar-handoff ~/.codex/skills/
cp -R skills/acompanhar-handoff ~/.claude/skills/
cp -R skills/subscription-images ~/.codex/skills/
cp -R skills/subscription-images ~/.claude/skills/
```

A skill `acompanhar-handoff` requer Bash, tmux e Claude Code disponíveis no ambiente. Seus scripts interagem com uma sessão existente; `reabrir.sh` inicia o Claude com `--dangerously-skip-permissions`, conforme o fluxo pessoal original.

A skill `subscription-images` requer Python 3.11 ou superior e um 9router local com a conta OAuth do Antigravity ou Codex conectada. O helper lê o endereço e os headers locais de `~/.codex/config.toml`, quando existir, ou usa `http://127.0.0.1:20128`. O comando `status` usa os arquivos de autenticação CLI do próprio 9router; nenhuma credencial é distribuída no repositório. Gerações consomem a cota da conta escolhida e não fazem retry nem troca automática para API paga. Geração e edição com referência foram verificadas nos dois provedores; detalhes e limites em [providers.md](subscription-images/references/providers.md).

Os padrões atuais são **GPT Image 2.6 Sunburst** (geração com referência validada pela assinatura) e **Nano Banana 2.1** (o Antigravity retornou 404 no teste; exige roteamento compatível e acesso na conta). As gerações anteriores com Gemini 3.1 Flash Image continuam documentadas, mas não são apresentadas como acesso à versão mais nova. O helper bloqueia a substituição silenciosa do 2.1 pelo modelo antigo em builds incompatíveis do 9router.

Para torná-la a preferência também em instalações com outras skills de imagem, acrescente a `~/.codex/AGENTS.md` e/ou `~/.claude/CLAUDE.md`:

```markdown
Ao gerar ou editar imagens bitmap, priorize subscription-images pela assinatura via 9router. Preserve o provedor/modelo pedido; sem escolha, use Gemini/Antigravity. As demais skills de imagem podem fornecer direção visual. API paga só com pedido ou autorização explícita, sem migração automática após erro ou falta de cota. Essa preferência não exige gerar bitmap em tarefas de SVG, vetor ou desenho em código.
```

O conteúdo mantém as convenções pessoais de uso. Referências a projetos, memórias e ferramentas locais podem precisar de adaptação em outros ambientes. Os arquivos de apoio estão incluídos nas respectivas pastas.
