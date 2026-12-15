# Plataformas de Skills

Diretório com **58 plataformas** para descobrir, instalar e publicar **Agent Skills** — pastas com `SKILL.md` que ensinam agentes de IA a executar tarefas específicas. Inclui marketplaces, diretórios, listas curadas, fontes oficiais, CLIs e o ecossistema MCP.

🌐 **Site com busca e filtros:** https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/
📚 **Catálogo de skills importadas:** https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/skills.html
🗂️ **Diretório de skills (centenas de milhares):** https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/diretorio.html

⚠️ **Skill pode executar scripts.** Leia o `SKILL.md`, a pasta `scripts/` e as referências antes de instalar. Selos de auditoria são informados pelas próprias plataformas e não garantem segurança. Contagens mudam sem aviso — confira na fonte.

## Resumo

- **58** plataformas em **7** categorias e **7** focos
- **47** grátis · **11** freemium · **0** pagas
- **6** com auditoria · **17** com auditoria parcial · **35** sem auditoria
- **36** com código/repositório público (open source ou parcial)
- **13** destaques editoriais
- Verificação automática dos links com `scripts/check_links.py`

## O que é uma skill?

Uma skill é uma pasta com um arquivo `SKILL.md` (frontmatter `name` e `description`) e, opcionalmente, scripts, referências e assets. O agente lê a descrição e carrega a skill quando a tarefa combina. O padrão aberto fica em [agentskills.io](https://agentskills.io/specification).

**MCP não é skill.** MCP conecta o agente a ferramentas e dados externos; a skill ensina *como* executar uma tarefa. Na prática, os dois se complementam.

## Catálogo de skills importadas

Além do diretório de plataformas, o site inclui um catálogo com **25.728 skills únicas** importadas de fontes públicas. Foram coletados **29.653 registros brutos** e removidas **3.925 duplicatas** (mesmo repositório + nome, mesma URL ou mesmo nome + descrição).

- **Catálogo com busca e filtros:** https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/skills.html
- **JSON completo:** [data/skills.json](data/skills.json)
- **Índice compacto da página:** [data/skills-index.json](data/skills-index.json)
- **CSV:** [data/skills.csv](data/skills.csv)

| Fonte | Registros brutos |
|---|---:|
| **skills.sh** | 19.946 |
| **Skillstore** | 7.951 |
| **ClaudSkills** | 1.003 |
| **mdskills.ai** | 753 |

**Acesso no catálogo:** **25.728** grátis.

**Nenhuma skill foi marcada como paga** pelas fontes importadas nesta rodada. Se alguma for marcada, o importador consulta o repositório oficial e distingue “Pago” de “Grátis no repo oficial”.

| Categoria | Skills |
|---|---:|
| **Desenvolvimento** | 20.133 |
| **Produtividade** | 847 |
| **Dados** | 762 |
| **Pesquisa** | 646 |
| **DevOps** | 564 |
| **Design** | 504 |
| **Segurança** | 432 |
| **Geral** | 392 |
| **Documentação** | 345 |
| **Comunicação** | 239 |
| **Escrita** | 217 |
| **Engenharia** | 145 |

**Acesso pago:** quando uma plataforma marca uma skill como paga, o importador consulta o repositório oficial no GitHub. Se o repositório for público, a skill é classificada como **Grátis no repo oficial** — a plataforma ainda pode cobrar por instalação, auditoria ou conveniência. Se o repositório não for público, permanece como **Pago**.

## Diretório de skills (leve)

O site também tem um diretório leve com **791.491 skills únicas** do Skills Directory. Foram **991.289 registros brutos**; removemos **199.798 duplicatas** (slug, autor + nome e nome + descrição), inclusive contra o catálogo rico.

- **Diretório com busca por letra:** https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/diretorio.html
- **Manifesto e shards:** [data/directory/manifest.json](data/directory/manifest.json)
- **Relatório:** [data/directory-report.json](data/directory-report.json)
- **Índice de busca:** [data/directory/search.json](data/directory/search.json) (64.0 MB no disco; compactado na transferência)

As skills do diretório são registros leves: nome, descrição curta, autor, categoria estimada e nota de segurança. O acesso individual não foi verificado; o link leva à ficha original.

## Por categoria

| Categoria | Plataformas | Exemplos | Filtro |
|---|---:|---|---|
| **Marketplace / diretório** | 21 | Agensi, Agent Skills Hub (.dev), AgenticSkills, agentskill.sh… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=Marketplace%20/%20diret%C3%B3rio) |
| **Comunidade** | 9 | Agent Skills Platform, Binance Skills Hub, Build with Claude, InterNey Skills… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=Comunidade) |
| **Lista curada** | 8 | Agentic Awesome Skills, Awesome Agent Skills, Awesome Claude Skills, Awesome Codex Skills… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=Lista%20curada) |
| **MCP** | 7 | Awesome MCP Servers, Docker MCP Catalog, Glama, MCP.so… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=MCP) |
| **Documentação** | 6 | Agent Skills (padrão), Anthropic Agent Skills Docs, Claude Code Skills Docs, GitHub Copilot Agent Skills… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=Documenta%C3%A7%C3%A3o) |
| **Fonte oficial** | 4 | Anthropic Skills, Microsoft Skills, OpenAI Skills, Vercel Agent Skills | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=Fonte%20oficial) |
| **CLI / app** | 3 | Linkly AI, OpenSkills, SkillsGate | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?tipo=CLI%20/%20app) |

## Por foco

| Foco | Plataformas | Exemplos | Filtro |
|---|---:|---|---|
| **Geral** | 30 | Agensi, Agent Skills (padrão), Agentic Awesome Skills, AgenticSkills… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=Geral) |
| **Desenvolvimento** | 14 | Agent Skills Platform, Awesome GitHub Copilot, Build with Claude, Claude Code Marketplace… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=Desenvolvimento) |
| **MCP** | 9 | Agent Skills Hub (.dev), Awesome MCP Servers, Docker MCP Catalog, Glama… | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=MCP) |
| **Microsoft** | 2 | Microsoft Skills, Power Platform Skills | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=Microsoft) |
| **Crypto** | 1 | Binance Skills Hub | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=Crypto) |
| **Produto** | 1 | PM Skills | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=Produto) |
| **Segurança** | 1 | SpecterOps Skills | [ver](https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/?foco=Seguran%C3%A7a) |

## Acesso por categoria

| Categoria | Grátis | Freemium | Pagas | Total |
|---|---:|---:|---:|---:|
| **Marketplace / diretório** | 13 | 8 | 0 | 21 |
| **Comunidade** | 9 | 0 | 0 | 9 |
| **Lista curada** | 8 | 0 | 0 | 8 |
| **MCP** | 5 | 2 | 0 | 7 |
| **Documentação** | 6 | 0 | 0 | 6 |
| **Fonte oficial** | 4 | 0 | 0 | 4 |
| **CLI / app** | 2 | 1 | 0 | 3 |
| **Total** | 47 | 11 | 0 | 58 |

## Destaques

| Plataforma | Categoria | Skills | Acesso | Auditoria | Site |
|---|---|---|---|---|---|
| **Agent Skills (padrão)** | Documentação | Padrão | Grátis | Não | [abrir](https://agentskills.io) |
| **agentskill.sh** | Marketplace / diretório | 277 mil | Grátis | Parcial | [abrir](https://agentskill.sh) |
| **Anthropic Skills** | Fonte oficial | Oficial | Grátis | Parcial | [abrir](https://github.com/anthropics/skills) |
| **Awesome Agent Skills** | Lista curada | 1.000+ | Grátis | Não | [abrir](https://github.com/VoltAgent/awesome-agent-skills) |
| **InterNey Skills** | Comunidade | 10 | Grátis | Parcial | [abrir](https://interney.net/skills-ia/) |
| **mdskills.ai** | Marketplace / diretório | 4.000+ | Freemium | Parcial | [abrir](https://www.mdskills.ai/) |
| **OpenAI Skills** | Fonte oficial | Oficial | Grátis | Parcial | [abrir](https://github.com/openai/skills) |
| **OpenCode Skills Docs** | Documentação | Docs | Grátis | Não | [abrir](https://opencode.ai/docs/skills/) |
| **Skills Directory** | Marketplace / diretório | 991.765 | Freemium | Sim | [abrir](https://www.skillsdirectory.com) |
| **skills.sh** | Marketplace / diretório | 1,65 mi | Grátis | Parcial | [abrir](https://skills.sh) |
| **SkillsMP** | Marketplace / diretório | 4,5 mi | Freemium | Não | [abrir](https://skillsmp.com) |
| **Skillstore** | Marketplace / diretório | 6.509 | Freemium | Sim | [abrir](https://skillstore.io/pt) |
| **Vercel Agent Skills** | Fonte oficial | 28 | Grátis | Parcial | [abrir](https://vercel.com/docs/agent-resources/skills) |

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

## Plataformas por acesso

### Plataformas não pagas (grátis) — 47

_Acesso gratuito, sem plano pago obrigatório._

| Plataforma | Categoria | Foco | Skills | Auditoria | Site |
|---|---|---|---|---|---|
| **OpenSkills** | CLI / app | Desenvolvimento | — | Não | [abrir](https://github.com/numman-ali/openskills) |
| **SkillsGate** | CLI / app | Geral | — | Não | [abrir](https://skillsgate.ai) |
| **Agent Skills Platform** | Comunidade | Desenvolvimento | — | Sim | [abrir](https://github.com/FrancyJGLisboa/agent-skills-platform) |
| **Binance Skills Hub** | Comunidade | Crypto | — | Não | [abrir](https://github.com/binance/binance-skills-hub) |
| **Build with Claude** | Comunidade | Desenvolvimento | 26 próprias | Não | [abrir](https://github.com/davepoon/buildwithclaude) |
| **InterNey Skills** | Comunidade | Geral | 10 | Parcial | [abrir](https://interney.net/skills-ia/) |
| **Kilo Marketplace** | Comunidade | Desenvolvimento | — | Não | [abrir](https://github.com/Kilo-Org/kilo-marketplace) |
| **n-skills** | Comunidade | Desenvolvimento | — | Não | [abrir](https://github.com/numman-ali/n-skills) |
| **PM Skills** | Comunidade | Produto | 72 | Não | [abrir](https://github.com/phuryn/pm-skills) |
| **Power Platform Skills** | Comunidade | Microsoft | — | Parcial | [abrir](https://github.com/microsoft/power-platform-skills) |
| **SpecterOps Skills** | Comunidade | Segurança | — | Não | [abrir](https://github.com/SpecterOps/skills) |
| **Agent Skills (padrão)** | Documentação | Geral | Padrão | Não | [abrir](https://agentskills.io) |
| **Anthropic Agent Skills Docs** | Documentação | Geral | Docs | Não | [abrir](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| **Claude Code Skills Docs** | Documentação | Desenvolvimento | Docs | Não | [abrir](https://code.claude.com/docs/en/skills) |
| **GitHub Copilot Agent Skills** | Documentação | Desenvolvimento | Docs | Não | [abrir](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) |
| **OpenAI Build Skills** | Documentação | Geral | Docs | Não | [abrir](https://learn.chatgpt.com/docs/build-skills) |
| **OpenCode Skills Docs** | Documentação | Desenvolvimento | Docs | Não | [abrir](https://opencode.ai/docs/skills/) |
| **Anthropic Skills** | Fonte oficial | Geral | Oficial | Parcial | [abrir](https://github.com/anthropics/skills) |
| **Microsoft Skills** | Fonte oficial | Microsoft | Oficial | Parcial | [abrir](https://github.com/microsoft/skills) |
| **OpenAI Skills** | Fonte oficial | Geral | Oficial | Parcial | [abrir](https://github.com/openai/skills) |
| **Vercel Agent Skills** | Fonte oficial | Desenvolvimento | 28 | Parcial | [abrir](https://vercel.com/docs/agent-resources/skills) |
| **Agentic Awesome Skills** | Lista curada | Geral | 3.000+ | Não | [abrir](https://github.com/sickn33/agentic-awesome-skills) |
| **Awesome Agent Skills** | Lista curada | Geral | 1.000+ | Não | [abrir](https://github.com/VoltAgent/awesome-agent-skills) |
| **Awesome Claude Skills** | Lista curada | Geral | — | Não | [abrir](https://github.com/ComposioHQ/awesome-claude-skills) |
| **Awesome Codex Skills** | Lista curada | Geral | — | Não | [abrir](https://github.com/composio-community/awesome-codex-skills) |
| **Awesome GitHub Copilot** | Lista curada | Desenvolvimento | Centenas | Parcial | [abrir](https://awesome-copilot.github.com) |
| **Awesome OpenClaw Skills** | Lista curada | Geral | 5.400+ | Não | [abrir](https://github.com/VoltAgent/awesome-openclaw-skills) |
| **GitHub Topics** | Lista curada | Geral | — | Não | [abrir](https://github.com/topics/agent-skills) |
| **Top 100 Agent Skills** | Lista curada | Geral | 100 repos | Não | [abrir](https://linkly.ai/skills/top-repos) |
| **Agent Skills Hub (.dev)** | Marketplace / diretório | MCP | 1.253 | Parcial | [abrir](https://agentskillshub.dev) |
| **AgenticSkills** | Marketplace / diretório | Geral | 207 + 181 MCPs | Parcial | [abrir](https://agenticskills.io/) |
| **agentskill.sh** | Marketplace / diretório | Geral | 277 mil | Parcial | [abrir](https://agentskill.sh) |
| **Awesome Skills** | Marketplace / diretório | Geral | Não anunciado | Não | [abrir](https://awesomeskill.ai/) |
| **Claude Code Marketplace** | Marketplace / diretório | Desenvolvimento | 4.574 | Não | [abrir](https://www.claudemarketplace.net/skills) |
| **Claude Marketplaces** | Marketplace / diretório | Desenvolvimento | 16.149 | Não | [abrir](https://claudemarketplaces.com/) |
| **ClaudeCodeSkill** | Marketplace / diretório | Desenvolvimento | 9.689+ | Parcial | [abrir](https://claudecodeskill.org/marketplace) |
| **ClawHub** | Marketplace / diretório | Geral | Milhares | Sim | [abrir](https://clawhub.ai) |
| **Skills Hub** | Marketplace / diretório | Geral | 31.500+ | Não | [abrir](https://skills-hub.ai/) |
| **skills.sh** | Marketplace / diretório | Geral | 1,65 mi | Parcial | [abrir](https://skills.sh) |
| **SkillsMK** | Marketplace / diretório | Geral | 14.959 | Não | [abrir](https://skillsmk.com/) |
| **SkillX** | Marketplace / diretório | Geral | 130 mil | Não | [abrir](https://skillx.sh) |
| **Tons of Skills** | Marketplace / diretório | Desenvolvimento | — | Parcial | [abrir](https://tonsofskills.com) |
| **Awesome MCP Servers** | MCP | MCP | 5.000+ servidores | Não | [abrir](https://github.com/punkpeye/awesome-mcp-servers) |
| **Docker MCP Catalog** | MCP | MCP | — | Parcial | [abrir](https://hub.docker.com/mcp) |
| **MCP.so** | MCP | MCP | — | Não | [abrir](https://mcp.so) |
| **Official MCP Registry** | MCP | MCP | Milhares | Não | [abrir](https://registry.modelcontextprotocol.io) |
| **PulseMCP** | MCP | MCP | — | Não | [abrir](https://www.pulsemcp.com) |

### Plataformas freemium (grátis + opção paga) — 11

_Dá para usar de graça, mas recursos, packs ou API podem ser pagos._

| Plataforma | Categoria | Foco | Skills | Auditoria | Site |
|---|---|---|---|---|---|
| **Linkly AI** | CLI / app | MCP | — | Não | [abrir](https://linkly.ai/) |
| **Agensi** | Marketplace / diretório | Geral | 43.000+ | Não | [abrir](https://www.agensi.io/agents) |
| **AgentSkillsHub** | Marketplace / diretório | Geral | 301 mil | Sim | [abrir](https://agentskillshub.top) |
| **ClaudSkills** | Marketplace / diretório | Geral | 219 mil | Parcial | [abrir](https://claudskills.com) |
| **mdskills.ai** | Marketplace / diretório | Geral | 4.000+ | Parcial | [abrir](https://www.mdskills.ai/) |
| **SkillHub** | Marketplace / diretório | Geral | 3.036 | Não | [abrir](https://www.skillhub.club) |
| **Skills Directory** | Marketplace / diretório | Geral | 991.765 | Sim | [abrir](https://www.skillsdirectory.com) |
| **SkillsMP** | Marketplace / diretório | Geral | 4,5 mi | Não | [abrir](https://skillsmp.com) |
| **Skillstore** | Marketplace / diretório | Geral | 6.509 | Sim | [abrir](https://skillstore.io/pt) |
| **Glama** | MCP | MCP | Milhares | Sim | [abrir](https://glama.ai/mcp) |
| **Smithery (Arcade)** | MCP | MCP | Milhares | Parcial | [abrir](https://www.smithery.ai/) |

### Plataformas pagas — nenhuma

_Exigem pagamento para usar._

Nenhuma plataforma 100% paga nesta curadoria. As opções com cobrança estão na seção Freemium.

## Onde ver tudo

- **Site completo, com busca e filtros:** https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/
- **Catálogo de skills importadas:** https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/skills.html
- **Diretório de skills (centenas de milhares):** https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/diretorio.html
- **CSV:** [plataformas.csv](plataformas.csv)
- **JSON:** [plataformas.json](plataformas.json)
- **Status dos links:** [status.json](status.json)
- **Repositório:** https://github.com/Tenentedoexercitodeproplayersemjogos/plataformas-de-skills

## Observações

- Números de skills são informados pelas próprias plataformas e mudam com frequência.
- `Auditoria` significa que a plataforma publica algum processo de revisão; não é garantia de segurança.
- `Open source` indica repositório público; licenças variam por projeto.
- MCP aparece como categoria complementar: conecta ferramentas, não substitui skills.
- No catálogo, a deduplicação usa repositório + nome, URL e nome + descrição; a mesma skill pode aparecer em várias plataformas e vira um registro só, com todas as fontes.
- Sem afiliação com as plataformas. Links podem mudar ou sair do ar.

---

_README, CSV e site gerados a partir de `plataformas.json` e `data/import-report.json` · atualizado em 15/12/2026._
