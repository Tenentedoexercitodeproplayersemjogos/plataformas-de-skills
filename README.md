# Plataformas de Skills

Diretório com **46 plataformas** para descobrir, instalar e publicar **Agent Skills** — pastas com `SKILL.md` que ensinam agentes de IA a executar tarefas específicas. Inclui marketplaces, diretórios, listas curadas, fontes oficiais, CLIs e o ecossistema MCP.

🌐 **Site com busca e filtros:** https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/

⚠️ **Skill pode executar scripts.** Leia o `SKILL.md`, a pasta `scripts/` e as referências antes de instalar. Selos de auditoria são informados pelas próprias plataformas e não garantem segurança. Contagens mudam sem aviso — confira na fonte.

## Resumo

- **46** plataformas em **7** tipos e **7** focos
- **38** grátis · **8** freemium
- **6** com auditoria · **12** com auditoria parcial · **28** sem auditoria
- **31** com código/repositório público (open source ou parcial)
- **10** destaques editoriais
- Verificação automática dos links com `scripts/check_links.py`

## O que é uma skill?

Uma skill é uma pasta com um arquivo `SKILL.md` (frontmatter `name` e `description`) e, opcionalmente, scripts, referências e assets. O agente lê a descrição e carrega a skill quando a tarefa combina. O padrão aberto fica em [agentskills.io](https://agentskills.io/specification).

**MCP não é skill.** MCP conecta o agente a ferramentas e dados externos; a skill ensina *como* executar uma tarefa. Na prática, os dois se complementam.

## Por tipo

| Tipo | Plataformas | Exemplos | Filtro |
|---|---:|---|---|
| **Marketplace / diretório** | 13 | Agent Skills Hub (.dev), agentskill.sh, AgentSkillsHub, Claude Code Marketplace… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=Marketplace%20/%20diret%C3%B3rio) |
| **Comunidade** | 8 | Agent Skills Platform, Binance Skills Hub, Build with Claude, Kilo Marketplace… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=Comunidade) |
| **Lista curada** | 7 | Agentic Awesome Skills, Awesome Agent Skills, Awesome Claude Skills, Awesome Codex Skills… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=Lista%20curada) |
| **MCP** | 7 | Awesome MCP Servers, Docker MCP Catalog, Glama, MCP.so… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=MCP) |
| **Documentação** | 6 | Agent Skills (padrão), Anthropic Agent Skills Docs, Claude Code Skills Docs, GitHub Copilot Agent Skills… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=Documenta%C3%A7%C3%A3o) |
| **Fonte oficial** | 3 | Anthropic Skills, Microsoft Skills, OpenAI Skills | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=Fonte%20oficial) |
| **CLI / app** | 2 | OpenSkills, SkillsGate | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=CLI%20/%20app) |

## Por foco

| Foco | Plataformas | Exemplos | Filtro |
|---|---:|---|---|
| **Geral** | 22 | Agent Skills (padrão), Agentic Awesome Skills, agentskill.sh, AgentSkillsHub… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=Geral) |
| **Desenvolvimento** | 11 | Agent Skills Platform, Awesome GitHub Copilot, Build with Claude, Claude Code Marketplace… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=Desenvolvimento) |
| **MCP** | 8 | Agent Skills Hub (.dev), Awesome MCP Servers, Docker MCP Catalog, Glama… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=MCP) |
| **Microsoft** | 2 | Microsoft Skills, Power Platform Skills | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=Microsoft) |
| **Crypto** | 1 | Binance Skills Hub | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=Crypto) |
| **Produto** | 1 | PM Skills | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=Produto) |
| **Segurança** | 1 | SpecterOps Skills | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=Seguran%C3%A7a) |

## Destaques

| Plataforma | Tipo | Skills | Acesso | Auditoria | Site |
|---|---|---|---|---|---|
| **Agent Skills (padrão)** | Documentação | Padrão | Grátis | Não | [abrir](https://agentskills.io) |
| **agentskill.sh** | Marketplace / diretório | 277 mil | Grátis | Parcial | [abrir](https://agentskill.sh) |
| **Anthropic Skills** | Fonte oficial | Oficial | Grátis | Parcial | [abrir](https://github.com/anthropics/skills) |
| **Awesome Agent Skills** | Lista curada | 1.000+ | Grátis | Não | [abrir](https://github.com/VoltAgent/awesome-agent-skills) |
| **OpenAI Skills** | Fonte oficial | Oficial | Grátis | Parcial | [abrir](https://github.com/openai/skills) |
| **OpenCode Skills Docs** | Documentação | Docs | Grátis | Não | [abrir](https://opencode.ai/docs/skills/) |
| **Skills Directory** | Marketplace / diretório | 991 mil | Freemium | Sim | [abrir](https://www.skillsdirectory.com) |
| **skills.sh** | Marketplace / diretório | 1,65 mi | Grátis | Parcial | [abrir](https://skills.sh) |
| **SkillsMP** | Marketplace / diretório | 4,5 mi | Freemium | Não | [abrir](https://skillsmp.com) |
| **Skillstore** | Marketplace / diretório | 6.509 | Freemium | Sim | [abrir](https://skillstore.io/pt) |

## Como instalar

O caminho mais comum é o CLI do [skills.sh](https://skills.sh):

```bash
# instalar uma skill de um repositório
npx skills add anthropics/skills

# instalar globalmente para agentes específicos
npx skills add owner/repo -g -a claude-code codex cursor opencode -y

# listar sem instalar
npx skills add owner/repo -l
```

Outros caminhos aparecem no campo `instalacao` de cada plataforma. Exemplos:

```bash
npx skillstore add @<pack>          # Skillstore
npx skillx-sh search "<tarefa>"      # SkillX
npm i -g openskills                 # OpenSkills
```

## Todas as plataformas

| Plataforma | Tipo | Foco | Acesso | Auditoria | Skills | Site |
|---|---|---|---|---|---|---|
| **Agent Skills (padrão)** | Documentação | Geral | Grátis | Não | Padrão | [abrir](https://agentskills.io) |
| **Agent Skills Hub (.dev)** | Marketplace / diretório | MCP | Grátis | Parcial | 1.253 | [abrir](https://agentskillshub.dev) |
| **Agent Skills Platform** | Comunidade | Desenvolvimento | Grátis | Sim | — | [abrir](https://github.com/FrancyJGLisboa/agent-skills-platform) |
| **Agentic Awesome Skills** | Lista curada | Geral | Grátis | Não | 3.000+ | [abrir](https://github.com/sickn33/agentic-awesome-skills) |
| **agentskill.sh** | Marketplace / diretório | Geral | Grátis | Parcial | 277 mil | [abrir](https://agentskill.sh) |
| **AgentSkillsHub** | Marketplace / diretório | Geral | Freemium | Sim | 301 mil | [abrir](https://agentskillshub.top) |
| **Anthropic Agent Skills Docs** | Documentação | Geral | Grátis | Não | Docs | [abrir](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| **Anthropic Skills** | Fonte oficial | Geral | Grátis | Parcial | Oficial | [abrir](https://github.com/anthropics/skills) |
| **Awesome Agent Skills** | Lista curada | Geral | Grátis | Não | 1.000+ | [abrir](https://github.com/VoltAgent/awesome-agent-skills) |
| **Awesome Claude Skills** | Lista curada | Geral | Grátis | Não | — | [abrir](https://github.com/ComposioHQ/awesome-claude-skills) |
| **Awesome Codex Skills** | Lista curada | Geral | Grátis | Não | — | [abrir](https://github.com/composio-community/awesome-codex-skills) |
| **Awesome GitHub Copilot** | Lista curada | Desenvolvimento | Grátis | Parcial | Centenas | [abrir](https://awesome-copilot.github.com) |
| **Awesome MCP Servers** | MCP | MCP | Grátis | Não | — | [abrir](https://github.com/punkpeye/awesome-mcp-servers) |
| **Awesome OpenClaw Skills** | Lista curada | Geral | Grátis | Não | 5.400+ | [abrir](https://github.com/VoltAgent/awesome-openclaw-skills) |
| **Binance Skills Hub** | Comunidade | Crypto | Grátis | Não | — | [abrir](https://github.com/binance/binance-skills-hub) |
| **Build with Claude** | Comunidade | Desenvolvimento | Grátis | Não | 26 próprias | [abrir](https://github.com/davepoon/buildwithclaude) |
| **Claude Code Marketplace** | Marketplace / diretório | Desenvolvimento | Grátis | Não | 4.574 | [abrir](https://www.claudemarketplace.net/skills) |
| **Claude Code Skills Docs** | Documentação | Desenvolvimento | Grátis | Não | Docs | [abrir](https://code.claude.com/docs/en/skills) |
| **ClaudSkills** | Marketplace / diretório | Geral | Freemium | Parcial | 219 mil | [abrir](https://claudskills.com) |
| **ClawHub** | Marketplace / diretório | Geral | Grátis | Sim | Milhares | [abrir](https://clawhub.ai) |
| **Docker MCP Catalog** | MCP | MCP | Grátis | Parcial | — | [abrir](https://hub.docker.com/mcp) |
| **GitHub Copilot Agent Skills** | Documentação | Desenvolvimento | Grátis | Não | Docs | [abrir](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) |
| **GitHub Topics** | Lista curada | Geral | Grátis | Não | — | [abrir](https://github.com/topics/agent-skills) |
| **Glama** | MCP | MCP | Freemium | Sim | Milhares | [abrir](https://glama.ai/mcp) |
| **Kilo Marketplace** | Comunidade | Desenvolvimento | Grátis | Não | — | [abrir](https://github.com/Kilo-Org/kilo-marketplace) |
| **MCP.so** | MCP | MCP | Grátis | Não | — | [abrir](https://mcp.so) |
| **Microsoft Skills** | Fonte oficial | Microsoft | Grátis | Parcial | Oficial | [abrir](https://github.com/microsoft/skills) |
| **n-skills** | Comunidade | Desenvolvimento | Grátis | Não | — | [abrir](https://github.com/numman-ali/n-skills) |
| **Official MCP Registry** | MCP | MCP | Grátis | Não | Milhares | [abrir](https://registry.modelcontextprotocol.io) |
| **OpenAI Build Skills** | Documentação | Geral | Grátis | Não | Docs | [abrir](https://learn.chatgpt.com/docs/build-skills) |
| **OpenAI Skills** | Fonte oficial | Geral | Grátis | Parcial | Oficial | [abrir](https://github.com/openai/skills) |
| **OpenCode Skills Docs** | Documentação | Desenvolvimento | Grátis | Não | Docs | [abrir](https://opencode.ai/docs/skills/) |
| **OpenSkills** | CLI / app | Desenvolvimento | Grátis | Não | — | [abrir](https://github.com/numman-ali/openskills) |
| **PM Skills** | Comunidade | Produto | Grátis | Não | 72 | [abrir](https://github.com/phuryn/pm-skills) |
| **Power Platform Skills** | Comunidade | Microsoft | Grátis | Parcial | — | [abrir](https://github.com/microsoft/power-platform-skills) |
| **PulseMCP** | MCP | MCP | Grátis | Não | — | [abrir](https://www.pulsemcp.com) |
| **SkillHub** | Marketplace / diretório | Geral | Freemium | Não | 3.036 | [abrir](https://www.skillhub.club) |
| **Skills Directory** | Marketplace / diretório | Geral | Freemium | Sim | 991 mil | [abrir](https://www.skillsdirectory.com) |
| **skills.sh** | Marketplace / diretório | Geral | Grátis | Parcial | 1,65 mi | [abrir](https://skills.sh) |
| **SkillsGate** | CLI / app | Geral | Grátis | Não | — | [abrir](https://skillsgate.ai) |
| **SkillsMP** | Marketplace / diretório | Geral | Freemium | Não | 4,5 mi | [abrir](https://skillsmp.com) |
| **Skillstore** | Marketplace / diretório | Geral | Freemium | Sim | 6.509 | [abrir](https://skillstore.io/pt) |
| **SkillX** | Marketplace / diretório | Geral | Grátis | Não | 130 mil | [abrir](https://skillx.sh) |
| **Smithery (Arcade)** | MCP | MCP | Freemium | Parcial | Milhares | [abrir](https://www.smithery.ai/) |
| **SpecterOps Skills** | Comunidade | Segurança | Grátis | Não | — | [abrir](https://github.com/SpecterOps/skills) |
| **Tons of Skills** | Marketplace / diretório | Desenvolvimento | Grátis | Parcial | — | [abrir](https://tonsofskills.com) |

## Onde ver tudo

- **Site completo, com busca e filtros:** https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/
- **CSV:** [plataformas.csv](plataformas.csv)
- **JSON:** [plataformas.json](plataformas.json)
- **Status dos links:** [status.json](status.json)
- **Repositório:** https://github.com/Tenentedoexercitodeproplayersemjogos/plataformas-de-skills

## Observações

- Números de skills são informados pelas próprias plataformas e mudam com frequência.
- `Auditoria` significa que a plataforma publica algum processo de revisão; não é garantia de segurança.
- `Open source` indica repositório público; licenças variam por projeto.
- MCP aparece como categoria complementar: conecta ferramentas, não substitui skills.
- Sem afiliação com as plataformas. Links podem mudar ou sair do ar.

---

_README, CSV e site gerados a partir de `plataformas.json` · atualizado em 12/12/2026._
