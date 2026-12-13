#!/usr/bin/env python3
"""Gera README.md e plataformas.csv a partir de plataformas.json."""
from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "plataformas.json"
README_PATH = ROOT / "README.md"
CSV_PATH = ROOT / "plataformas.csv"
SITE = "https://tenentedoexercitodeproplayersemjogos.github.io/plataformas-de-skills/"
REPO = "https://github.com/Tenentedoexercitodeproplayersemjogos/plataformas-de-skills"
ACCESS_ORDER = {"Grátis": 0, "Freemium": 1, "Pago": 2}
ACCESS_LABEL = {
    "Grátis": "Plataformas não pagas (grátis)",
    "Freemium": "Plataformas freemium (grátis + opção paga)",
    "Pago": "Plataformas pagas",
}
ACCESS_NOTE = {
    "Grátis": "Acesso gratuito, sem plano pago obrigatório.",
    "Freemium": "Dá para usar de graça, mas recursos, packs ou API podem ser pagos.",
    "Pago": "Exigem pagamento para usar.",
}


def md(value: object) -> str:
    text = "" if value is None else str(value)
    return text.replace("|", r"\|").replace("\n", " ").strip()


def filtro(param: str, value: str) -> str:
    return f"{SITE}?{param}={quote(value)}"


def num(value: int | None) -> str:
    return f"{value:,}".replace(",", ".") if value is not None else "—"


def link(url: str, label: str | None = None) -> str:
    if not url:
        return "—"
    return f"[{label or url}]({url})"


def exemplos(items: list[dict], key: str, value: str, limit: int = 4) -> str:
    names = [item["nome"] for item in items if item[key] == value]
    shown = ", ".join(names[:limit])
    return shown + ("…" if len(names) > limit else "")


def main() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    data.sort(key=lambda item: item["nome"].casefold())

    tipos = Counter(item["tipo"] for item in data)
    focos = Counter(item["foco"] for item in data)
    acessos = Counter(item["acesso"] for item in data)
    auditorias = Counter(item["auditoria"] for item in data)
    abertos = sum(1 for item in data if item["open_source"] in {"Sim", "Parcial"})
    destaques = [item for item in data if item.get("destaque")]

    lines: list[str] = []
    add = lines.append

    add("# Plataformas de Skills")
    add("")
    add(
        f"Diretório com **{len(data)} plataformas** para descobrir, instalar e publicar "
        "**Agent Skills** — pastas com `SKILL.md` que ensinam agentes de IA a executar "
        "tarefas específicas. Inclui marketplaces, diretórios, listas curadas, fontes "
        "oficiais, CLIs e o ecossistema MCP."
    )
    add("")
    add(f"🌐 **Site com busca e filtros:** {SITE}")
    add(f"📚 **Catálogo de skills importadas:** {SITE}skills.html")
    add(f"🗂️ **Diretório de skills (centenas de milhares):** {SITE}diretorio.html")
    add("")
    add(
        "⚠️ **Skill pode executar scripts.** Leia o `SKILL.md`, a pasta `scripts/` e as "
        "referências antes de instalar. Selos de auditoria são informados pelas próprias "
        "plataformas e não garantem segurança. Contagens mudam sem aviso — confira na fonte."
    )
    add("")
    add("## Resumo")
    add("")
    add(f"- **{len(data)}** plataformas em **{len(tipos)}** categorias e **{len(focos)}** focos")
    add(
        f"- **{acessos.get('Grátis', 0)}** grátis · "
        f"**{acessos.get('Freemium', 0)}** freemium · "
        f"**{acessos.get('Pago', 0)}** pagas"
    )
    add(
        f"- **{auditorias.get('Sim', 0)}** com auditoria · **{auditorias.get('Parcial', 0)}** "
        f"com auditoria parcial · **{auditorias.get('Não', 0)}** sem auditoria"
    )
    add(f"- **{abertos}** com código/repositório público (open source ou parcial)")
    add(f"- **{len(destaques)}** destaques editoriais")
    add("- Verificação automática dos links com `scripts/check_links.py`")
    add("")
    add("## O que é uma skill?")
    add("")
    add(
        "Uma skill é uma pasta com um arquivo `SKILL.md` (frontmatter `name` e "
        "`description`) e, opcionalmente, scripts, referências e assets. O agente lê a "
        "descrição e carrega a skill quando a tarefa combina. O padrão aberto fica em "
        "[agentskills.io](https://agentskills.io/specification)."
    )
    add("")
    add(
        "**MCP não é skill.** MCP conecta o agente a ferramentas e dados externos; a skill "
        "ensina *como* executar uma tarefa. Na prática, os dois se complementam."
    )
    add("")
    report_path = ROOT / "data" / "import-report.json"
    report = None
    if report_path.exists():
        try:
            report = json.loads(report_path.read_text(encoding="utf-8"))
        except Exception:
            report = None
    if report:
        add("## Catálogo de skills importadas")
        add("")
        add(
            f"Além do diretório de plataformas, o site inclui um catálogo com "
            f"**{num(report['total'])} skills únicas** importadas de fontes públicas. "
            f"Foram coletados **{num(report.get('brutos', report['total']))} registros brutos** e "
            f"removidas **{num(report.get('duplicados_removidos', 0))} duplicatas** "
            f"(mesmo repositório + nome, mesma URL ou mesmo nome + descrição)."
        )
        add("")
        add(f"- **Catálogo com busca e filtros:** {SITE}skills.html")
        add(f"- **JSON completo:** [data/skills.json](data/skills.json)")
        add(f"- **Índice compacto da página:** [data/skills-index.json](data/skills-index.json)")
        add(f"- **CSV:** [data/skills.csv](data/skills.csv)")
        add("")
        fontes = report.get("por_plataforma_origem") or {}
        if fontes:
            add("| Fonte | Registros brutos |")
            add("|---|---:|")
            for fonte, count in fontes.items():
                add(f"| **{md(fonte)}** | {num(count)} |")
            add("")
        acessos_catalogo = report.get("acesso") or {}
        if acessos_catalogo:
            resumo = " · ".join(
                f"**{num(count)}** {nome.lower()}" for nome, count in acessos_catalogo.items()
            )
            add(f"**Acesso no catálogo:** {resumo}.")
            if not any(nome in ("Pago", "Freemium") for nome in acessos_catalogo):
                add("")
                add(
                    "**Nenhuma skill foi marcada como paga** pelas fontes importadas nesta rodada. "
                    "Se alguma for marcada, o importador consulta o repositório oficial e distingue "
                    "“Pago” de “Grátis no repo oficial”."
                )
            add("")
        cats = report.get("categorias") or {}
        if cats:
            add("| Categoria | Skills |")
            add("|---|---:|")
            for cat, count in list(cats.items())[:12]:
                add(f"| **{md(cat)}** | {num(count)} |")
            add("")
        add(
            "**Acesso pago:** quando uma plataforma marca uma skill como paga, o importador "
            "consulta o repositório oficial no GitHub. Se o repositório for público, a skill "
            "é classificada como **Grátis no repo oficial** — a plataforma ainda pode cobrar "
            "por instalação, auditoria ou conveniência. Se o repositório não for público, "
            "permanece como **Pago**."
        )
        add("")
    dir_report_path = ROOT / "data" / "directory-report.json"
    if dir_report_path.exists():
        try:
            dir_report = json.loads(dir_report_path.read_text(encoding="utf-8"))
        except Exception:
            dir_report = None
        if dir_report:
            add("## Diretório de skills (leve)")
            add("")
            add(
                f"O site também tem um diretório leve com **{num(dir_report.get('total', 0))} "
                f"skills únicas** do Skills Directory. Foram **{num(dir_report.get('brutos', 0))} "
                f"registros brutos**; removemos **{num(dir_report.get('ignorados_duplicados', 0))} "
                "duplicatas** (slug, autor + nome e nome + descrição), inclusive contra o catálogo rico."
            )
            add("")
            add(f"- **Diretório com busca por letra:** {SITE}diretorio.html")
            add("- **Manifesto e shards:** [data/directory/manifest.json](data/directory/manifest.json)")
            add("- **Relatório:** [data/directory-report.json](data/directory-report.json)")
            add(
                f"- **Índice de busca:** [data/directory/search.json](data/directory/search.json) "
                f"({dir_report.get('tamanho_busca_mb', 0)} MB no disco; compactado na transferência)"
            )
            add("")
            add(
                "As skills do diretório são registros leves: nome, descrição curta, autor, "
                "categoria estimada e nota de segurança. O acesso individual não foi verificado; "
                "o link leva à ficha original."
            )
            add("")
    add("## Por categoria")
    add("")
    add("| Categoria | Plataformas | Exemplos | Filtro |")
    add("|---|---:|---|---|")
    for tipo, count in tipos.most_common():
        add(
            f"| **{md(tipo)}** | {count} | {md(exemplos(data, 'tipo', tipo))} | "
            f"[ver]({filtro('tipo', tipo)}) |"
        )
    add("")
    add("## Por foco")
    add("")
    add("| Foco | Plataformas | Exemplos | Filtro |")
    add("|---|---:|---|---|")
    for foco, count in focos.most_common():
        add(
            f"| **{md(foco)}** | {count} | {md(exemplos(data, 'foco', foco))} | "
            f"[ver]({filtro('foco', foco)}) |"
        )
    add("")
    add("## Acesso por categoria")
    add("")
    add("| Categoria | Grátis | Freemium | Pagas | Total |")
    add("|---|---:|---:|---:|---:|")
    for tipo, count in tipos.most_common():
        gratis = sum(1 for i in data if i["tipo"] == tipo and i["acesso"] == "Grátis")
        freemium = sum(1 for i in data if i["tipo"] == tipo and i["acesso"] == "Freemium")
        pagas = sum(1 for i in data if i["tipo"] == tipo and i["acesso"] == "Pago")
        add(f"| **{md(tipo)}** | {gratis} | {freemium} | {pagas} | {count} |")
    add(
        f"| **Total** | {acessos.get('Grátis', 0)} | {acessos.get('Freemium', 0)} | "
        f"{acessos.get('Pago', 0)} | {len(data)} |"
    )
    add("")
    add("## Destaques")
    add("")
    add("| Plataforma | Categoria | Skills | Acesso | Auditoria | Site |")
    add("|---|---|---|---|---|---|")
    for item in sorted(destaques, key=lambda x: x["nome"].casefold()):
        add(
            f"| **{md(item['nome'])}** | {md(item['tipo'])} | {md(item['skills'])} | "
            f"{md(item['acesso'])} | {md(item['auditoria'])} | {link(item['site'], 'abrir')} |"
        )
    add("")
    add("## Como instalar")
    add("")
    add("O caminho mais comum é o CLI do [skills.sh](https://skills.sh):")
    add("")
    add("```bash")
    add("# instalar uma skill de um repositório")
    add("npx skills add anthropics/skills")
    add("")
    add("# instalar globalmente para agentes específicos")
    add("npx skills add owner/repo -g -a claude-code codex cursor opencode -y")
    add("")
    add("# listar sem instalar")
    add("npx skills add owner/repo -l")
    add("```")
    add("")
    add("Outros caminhos aparecem no campo `instalacao` de cada plataforma. Exemplos:")
    add("")
    add("```bash")
    add("npx skillstore add @<pack>          # Skillstore")
    add("npx skillx-sh search \"<tarefa>\"      # SkillX")
    add("npm i -g openskills                 # OpenSkills")
    add("```")
    add("")
    add("## Plataformas por acesso")
    add("")
    for acesso in ("Grátis", "Freemium", "Pago"):
        items = [item for item in data if item["acesso"] == acesso]
        items.sort(key=lambda item: (item["tipo"].casefold(), item["nome"].casefold()))
        add(f"### {ACCESS_LABEL[acesso]} — {len(items) if items else 'nenhuma'}")
        add("")
        add(f"_{ACCESS_NOTE[acesso]}_")
        add("")
        if not items:
            add("Nenhuma plataforma 100% paga nesta curadoria. As opções com cobrança estão na seção Freemium.")
            add("")
            continue
        add("| Plataforma | Categoria | Foco | Skills | Auditoria | Site |")
        add("|---|---|---|---|---|---|")
        for item in items:
            site_url = item.get("site") or item.get("github") or ""
            add(
                f"| **{md(item['nome'])}** | {md(item['tipo'])} | {md(item['foco'])} | "
                f"{md(item['skills'])} | {md(item['auditoria'])} | {link(site_url, 'abrir')} |"
            )
        add("")
    add("## Onde ver tudo")
    add("")
    add(f"- **Site completo, com busca e filtros:** {SITE}")
    add(f"- **Catálogo de skills importadas:** {SITE}skills.html")
    add(f"- **Diretório de skills (centenas de milhares):** {SITE}diretorio.html")
    add(f"- **CSV:** [plataformas.csv](plataformas.csv)")
    add(f"- **JSON:** [plataformas.json](plataformas.json)")
    add("- **Status dos links:** [status.json](status.json)")
    add("- **Repositório:** " + REPO)
    add("")
    add("## Observações")
    add("")
    add("- Números de skills são informados pelas próprias plataformas e mudam com frequência.")
    add("- `Auditoria` significa que a plataforma publica algum processo de revisão; não é garantia de segurança.")
    add("- `Open source` indica repositório público; licenças variam por projeto.")
    add("- MCP aparece como categoria complementar: conecta ferramentas, não substitui skills.")
    add("- No catálogo, a deduplicação usa repositório + nome, URL e nome + descrição; a mesma skill pode aparecer em várias plataformas e vira um registro só, com todas as fontes.")
    add("- Sem afiliação com as plataformas. Links podem mudar ou sair do ar.")
    add("")
    add("---")
    add("")
    add(f"_README, CSV e site gerados a partir de `plataformas.json` e `data/import-report.json` · atualizado em {date.today().strftime('%d/%m/%Y')}._")

    README_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    fields = [
        "id", "nome", "tipo", "foco", "descricao", "skills", "skills_num", "acesso",
        "open_source", "auditoria", "idiomas", "agentes", "site", "github", "docs",
        "instalacao", "destaque", "obs",
    ]
    with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        csv_items = sorted(
            data,
            key=lambda item: (
                ACCESS_ORDER.get(item["acesso"], 9),
                item["tipo"].casefold(),
                item["nome"].casefold(),
            ),
        )
        for item in csv_items:
            row = {key: item.get(key, "") for key in fields}
            row["idiomas"] = "; ".join(item.get("idiomas") or [])
            row["agentes"] = "; ".join(item.get("agentes") or [])
            row["destaque"] = "Sim" if item.get("destaque") else "Não"
            writer.writerow(row)

    print(f"README.md: {len(lines)} linhas")
    print(f"plataformas.csv: {len(data)} registros")
    print(f"Categorias: {len(tipos)} | Focos: {len(focos)} | Destaques: {len(destaques)}")


if __name__ == "__main__":
    main()
