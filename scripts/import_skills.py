#!/usr/bin/env python3
"""Importa metadados de skills, remove duplicatas e gera data/skills.json.

Fontes implementadas:
  - Skillstore (API pública)
  - skills.sh (sitemap + JSON-LD das páginas)
  - mdskills.ai (sitemap + JSON-LD)
  - ClaudSkills (sitemap + JSON-LD/HTML)

Regra de deduplicação:
  - chave principal: repositorio GitHub canonico + nome normalizado da skill
  - fallback: autor + nome normalizado
  - a mesma skill encontrada em varias plataformas vira um registro com
    a lista `fontes`.

Acesso pago:
  - se a plataforma marcar a skill como paga, o script consulta o repositorio
    oficial no GitHub. Se o repo for publico, a skill e marcada como
    "Grátis no repo oficial" (a plataforma pode cobrar por conveniencia).
  - se o repo nao for publico, permanece "Pago".
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CACHE = ROOT / ".cache" / "skills"
RAW = DATA / "raw"
for p in (DATA, CACHE, RAW):
    p.mkdir(parents=True, exist_ok=True)

UA = "SkillsCatalog/1.0 (+https://github.com/Tenentedoexercitodeproplayersemjogos/plataformas-de-skills)"
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"})

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
ACCESS_CACHE_PATH = CACHE / "access.json"
ACCESS_CACHE: dict[str, dict[str, Any]] = {}
if ACCESS_CACHE_PATH.exists():
    try:
        ACCESS_CACHE = json.loads(ACCESS_CACHE_PATH.read_text(encoding="utf-8"))
    except Exception:
        ACCESS_CACHE = {}

CATEGORY_MAP = {
    "coding": "Desenvolvimento",
    "development": "Desenvolvimento",
    "developerapplication": "Desenvolvimento",
    "devops": "DevOps",
    "testing": "Testes",
    "security": "Segurança",
    "documentation": "Documentação",
    "docs": "Documentação",
    "data": "Dados",
    "ai-ml": "IA / ML",
    "ai": "IA / ML",
    "ml": "IA / ML",
    "frontend": "Frontend",
    "backend": "Backend",
    "mobile": "Mobile",
    "cloud": "Cloud",
    "productivity": "Produtividade",
    "writing": "Escrita",
    "design": "Design",
    "meta": "Meta",
    "integration": "Integração",
    "communication": "Comunicação",
    "research": "Pesquisa",
    "collections": "Coleções",
    "documents": "Documentos",
    "document": "Documentos",
    "business": "Negócios",
    "marketing": "Marketing",
    "sales": "Vendas",
    "growth": "Growth",
    "content": "Conteúdo",
    "product": "Produto",
    "science": "Ciência",
    "ads": "Anúncios",
    "tools": "Ferramentas",
    "engineering": "Engenharia",
    "general": "Geral",
    "other": "Outros",
    "uncategorized": "Outros",
    "marketing & sales": "Marketing",
    "games & 3d": "Games / 3D",
    "testing & qa": "Testes",
    "writing & docs": "Escrita",
    "api & backend": "Backend",
    "web & frontend": "Frontend",
    "science & research": "Pesquisa",
    "growth & marketing": "Growth",
    "product & design": "Produto",
    "data & analytics": "Dados",
    "ai & ml": "IA / ML",
    "devops & cloud": "DevOps",
    "security & compliance": "Segurança",
    "mobile & apps": "Mobile",
    "content & media": "Conteúdo",
    "business & finance": "Negócios",
    "communication & collaboration": "Comunicação",
    "tools & utilities": "Ferramentas",
    "office": "Produtividade",
    "legal": "Jurídico",
    "research & academic": "Pesquisa",
    "finance & commerce": "Negócios",
    "video & podcast": "Conteúdo",
    "design & creative": "Design",
    "git & workflow": "Git & Workflow",
    "databases": "Dados",
}


def log(msg: str) -> None:
    print(msg, flush=True)


def clean(value: Any, limit: int | None = None) -> str:
    text = "" if value is None else str(value)
    text = re.sub(r"\s+", " ", text).strip()
    if limit and len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text


def norm_name(value: Any) -> str:
    text = unicodedata.normalize("NFKD", clean(value)).encode("ascii", "ignore").decode()
    text = text.lower().replace("_", "-").replace(" ", "-")
    text = re.sub(r"[^a-z0-9-]+", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return text


def norm_category(value: Any) -> str:
    key = clean(value).lower()
    if not key:
        return "Geral"
    return CATEGORY_MAP.get(key, clean(value, 40) or "Geral")


def parse_github(url: str | None) -> tuple[str | None, str | None]:
    """Retorna (owner/repo, caminho) canonico de uma URL do GitHub."""
    if not url:
        return None, None
    m = re.match(r"https?://github\.com/([^/?#]+)/([^/?#]+)(.*)", url, re.I)
    if not m:
        return None, None
    owner, repo, rest = m.group(1), m.group(2), m.group(3) or ""
    repo = re.sub(r"\.git$", "", repo, flags=re.I)
    path = None
    parts = [p for p in rest.split("/") if p]
    if len(parts) >= 3 and parts[0] in ("tree", "blob"):
        path = "/".join(parts[2:])
        path = re.sub(r"/?SKILL\.md$", "", path, flags=re.I).strip("/")
    return f"{owner}/{repo}", path or None


def canonical_repo(url: str | None) -> str | None:
    repo, _ = parse_github(url)
    if not repo:
        return None
    owner, name = repo.split("/", 1)
    return f"{owner.lower()}/{name.lower()}"


def repo_url(repo: str | None) -> str:
    return f"https://github.com/{repo}" if repo else ""


def url_key(url: str | None) -> str:
    text = clean(url).lower()
    text = re.sub(r"^https?://(www\.)?", "", text).rstrip("/")
    text = re.sub(r"^(www\.)?mdskills\.ai/(?:zh|fr|de|es|pt|ja|ko|ar)/", "mdskills.ai/", text)
    return "url::" + text


def desc_signature(rec: dict[str, Any]) -> str | None:
    """Assinatura nome + descrição para pegar cópias entre plataformas/repos."""
    name = norm_name(rec.get("nome"))
    desc = unicodedata.normalize("NFKD", clean(rec.get("descricao"))).encode("ascii", "ignore").decode().lower()
    desc = re.sub(r"[^a-z0-9]+", " ", desc).strip()
    if len(name) < 3 or len(desc) < 60:
        return None
    digest = hashlib.sha1(desc[:400].encode("utf-8")).hexdigest()[:16]
    return f"sig::{name}::{digest}"


def dedup_keys(rec: dict[str, Any]) -> list[str]:
    keys: list[str] = []
    repo = canonical_repo(rec.get("repo"))
    name = norm_name(rec.get("nome"))
    raw_path = clean(rec.get("caminho")).strip("/")
    last = norm_name(raw_path.split("/")[-1]) if raw_path else ""
    if repo and name:
        keys.append(f"{repo}::{name}")
    if repo and last and last != name:
        keys.append(f"{repo}::path::{last}")
    if name and rec.get("autor"):
        keys.append(f"autor::{norm_name(rec['autor'])}::{name}")
    sig = desc_signature(rec)
    if sig:
        keys.append(sig)
    if rec.get("url"):
        keys.append(url_key(rec.get("url")))
    return list(dict.fromkeys(keys))


def get(url: str, *, timeout: int = 30, retries: int = 3, **kwargs: Any) -> requests.Response | None:
    last: Exception | None = None
    for attempt in range(retries):
        try:
            r = SESSION.get(url, timeout=timeout, **kwargs)
            if r.status_code == 429:
                wait = min(30, 2 ** attempt * 2)
                time.sleep(wait)
                continue
            if r.status_code >= 500:
                time.sleep(1 + attempt)
                continue
            return r
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(1 + attempt)
    if last:
        log(f"  ! falha {url}: {last}")
    return None


def get_json(url: str, **kwargs: Any) -> Any:
    r = get(url, **kwargs)
    if r is None or r.status_code != 200:
        return None
    try:
        return r.json()
    except Exception:
        return None


def get_text(url: str, **kwargs: Any) -> str | None:
    r = get(url, **kwargs)
    if r is None or r.status_code != 200:
        return None
    return r.text


def jsonld_blocks(html: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S | re.I):
        try:
            data = json.loads(raw)
        except Exception:
            continue
        if isinstance(data, dict):
            if isinstance(data.get("@graph"), list):
                out.extend(x for x in data["@graph"] if isinstance(x, dict))
            else:
                out.append(data)
        elif isinstance(data, list):
            out.extend(x for x in data if isinstance(x, dict))
    return out


def meta_description(html: str) -> str:
    m = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', html, re.I)
    if not m:
        m = re.search(r'<meta[^>]+property="og:description"[^>]+content="([^"]*)"', html, re.I)
    if not m:
        return ""
    import html as html_mod
    return clean(html_mod.unescape(m.group(1)))


def first_github(html: str) -> str:
    urls = re.findall(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/(?:tree|blob)/[^\"'<\s\\]+)?", html)
    urls = [u.rstrip("\\") for u in urls]
    for u in urls:
        if "/blob/" in u or "/tree/" in u:
            return u
    return urls[0] if urls else ""


def install_for(rec: dict[str, Any]) -> str:
    plat = rec.get("plataforma")
    author = clean(rec.get("autor"))
    name = norm_name(rec.get("nome"))
    repo = canonical_repo(rec.get("repo"))
    if plat == "skills.sh" and repo:
        return f"npx skills add {repo}"
    if plat == "Skillstore" and author and name:
        return f"npx skillstore add {author}/{name}"
    if plat == "mdskills.ai" and author and name:
        return f"npx mdskills install {author}/{name}"
    if plat == "ClaudSkills" and name:
        return f"curl -fsSL {rec.get('url')}SKILL.md -o ~/.claude/skills/{name}/SKILL.md"
    if repo:
        return f"npx skills add {repo}"
    return ""


def make_record(**kw: Any) -> dict[str, Any]:
    rec = {
        "id": "",
        "nome": clean(kw.get("nome")),
        "descricao": clean(kw.get("descricao"), 600),
        "autor": clean(kw.get("autor")),
        "repo": clean(kw.get("repo")),
        "caminho": clean(kw.get("caminho")),
        "url": clean(kw.get("url")),
        "plataforma": clean(kw.get("plataforma")),
        "categoria": norm_category(kw.get("categoria")),
        "licenca": clean(kw.get("licenca")),
        "idiomas": kw.get("idiomas") or ["Inglês"],
        "instalacoes": int(kw["instalacoes"]) if str(kw.get("instalacoes") or "").isdigit() else None,
        "risco": clean(kw.get("risco")),
        "acesso": clean(kw.get("acesso")) or "Grátis",
        "acesso_verificado": "",
        "obs_acesso": "",
        "instalacao": clean(kw.get("instalacao")),
        "atualizado": clean(kw.get("atualizado")),
        "fontes": kw.get("fontes") or [],
    }
    if not rec["instalacao"]:
        rec["instalacao"] = install_for(rec)
    return rec


def dedupe(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Agrupa duplicatas por repo+nome, autor+nome, URL e nome+descrição.

    A união é transitiva: se A e B têm o mesmo repo/nome e B e C têm a mesma
    descrição, os três viram um registro só. O registro com mais metadados
    vira a base e as demais fontes são anexadas em `fontes`.
    """
    n = len(records)
    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    seen: dict[str, int] = {}
    for i, rec in enumerate(records):
        for key in dedup_keys(rec):
            if key in seen:
                union(seen[key], i)
            else:
                seen[key] = i

    groups: dict[int, list[dict[str, Any]]] = {}
    for i, rec in enumerate(records):
        groups.setdefault(find(i), []).append(rec)

    def score(rec: dict[str, Any]) -> tuple:
        plat_rank = {"skills.sh": 6, "mdskills.ai": 5, "Skillstore": 4, "ClaudSkills": 3}
        return (
            1 if rec.get("repo") else 0,
            min(len(rec.get("descricao") or ""), 300),
            1 if rec.get("instalacoes") else 0,
            1 if rec.get("licenca") else 0,
            1 if rec.get("caminho") else 0,
            plat_rank.get(rec.get("plataforma") or "", 0),
        )

    out: list[dict[str, Any]] = []
    multi = 0
    for members in groups.values():
        members.sort(key=score, reverse=True)
        base = dict(members[0])
        member_urls = {url_key(m.get("url")) for m in members if m.get("url")}
        base["fontes"] = []
        plataformas: set[str] = set()
        idiomas: set[str] = set()
        for m in members:
            if m.get("plataforma"):
                plataformas.add(m["plataforma"])
            for p in m.get("plataformas") or []:
                if p:
                    plataformas.add(p)
            for idioma in m.get("idiomas") or []:
                idiomas.add(idioma)
            for f in m.get("fontes") or []:
                if f.get("plataforma") and f not in base["fontes"]:
                    base["fontes"].append(f)
            src = {"plataforma": m.get("plataforma") or "", "url": m.get("url") or ""}
            if src["plataforma"] and src not in base["fontes"]:
                base["fontes"].append(src)
            for field in ("repo", "caminho", "licenca", "risco", "atualizado", "autor", "instalacao"):
                if not base.get(field) and m.get(field):
                    base[field] = m[field]
            if len(m.get("descricao") or "") > len(base.get("descricao") or ""):
                base["descricao"] = m["descricao"]
            if (m.get("instalacoes") or 0) > (base.get("instalacoes") or 0):
                base["instalacoes"] = m["instalacoes"]
            if base.get("categoria") in ("", "Geral", "Outros") and m.get("categoria") not in ("", "Geral", "Outros"):
                base["categoria"] = m["categoria"]
            if not base.get("acesso_verificado") and m.get("acesso_verificado"):
                base["acesso_verificado"] = m["acesso_verificado"]
                base["obs_acesso"] = m.get("obs_acesso") or ""
        if len({u for u in member_urls}) > 1:
            multi += 1
        base["fontes"].sort(key=lambda f: (f["plataforma"], f["url"]))
        base["plataformas"] = sorted(plataformas)
        base["idiomas"] = sorted(idiomas) or ["Inglês"]
        anchor = (base.get("repo") or "") + "::" + norm_name(base.get("nome")) + "::" + (base.get("url") or "")
        base["id"] = hashlib.sha1(anchor.encode("utf-8")).hexdigest()[:12]
        base.pop("_key", None)
        out.append(base)

    out.sort(key=lambda x: (x["nome"].casefold(), x["autor"].casefold()))
    stats = {
        "brutos": n,
        "unicos": len(out),
        "duplicados_removidos": n - len(out),
        "grupos_com_varias_fontes": multi,
        "por_plataforma_origem": dict(Counter(r["plataforma"] for r in records).most_common()),
        "por_plataforma": dict(Counter(r["plataforma"] for r in out).most_common()),
    }
    return out, stats


# ---------------------------------------------------------------------------
# Fontes
# ---------------------------------------------------------------------------

def import_skillstore(limit: int = 0) -> list[dict[str, Any]]:
    log("Skillstore: consultando API…")
    out: list[dict[str, Any]] = []
    page = 1
    total = None
    while True:
        data = get_json(f"https://skillstore.io/api/skills?page={page}&limit=100")
        if not data:
            break
        items = data.get("data") or []
        total = data.get("total")
        for item in items:
            repo, path = parse_github(item.get("repo"))
            author = clean(item.get("githubUsername") or item.get("author"))
            nome = clean(item.get("displayName") or item.get("slug"))
            slug = clean(item.get("slug"))
            short = slug[len(author) + 1:] if author and slug.startswith(author + "-") else slug
            rec = make_record(
                nome=nome,
                descricao=item.get("aiDescription") or item.get("description") or "",
                autor=author,
                repo=repo_url(repo),
                caminho=path or "",
                url=f"https://skillstore.io/skills/{slug}",
                plataforma="Skillstore",
                categoria=item.get("category"),
                licenca=item.get("license") or "",
                instalacoes=(item.get("stats") or {}).get("downloadCount"),
                risco=item.get("riskLevel") or "",
                acesso="Grátis",
                instalacao=f"npx skillstore add {author}/{short}" if author else "",
                atualizado=item.get("updatedAt") or "",
                fontes=[{"plataforma": "Skillstore", "url": f"https://skillstore.io/skills/{slug}"}],
            )
            out.append(rec)
        log(f"  página {page}: {len(items)} (total {total})")
        if not items or (total and len(out) >= total) or (limit and len(out) >= limit):
            break
        page += 1
    if limit:
        out = out[:limit]
    return out


def import_skills_sh(limit: int = 0, workers: int = 8) -> list[dict[str, Any]]:
    log("skills.sh: lendo sitemaps…")
    urls: list[str] = []
    for sm in ("https://www.skills.sh/sitemap-skills-1.xml", "https://www.skills.sh/sitemap-skills-2.xml"):
        text = get_text(sm)
        if text:
            urls.extend(re.findall(r"<loc>(.*?)</loc>", text))
    urls = list(dict.fromkeys(urls))
    if limit:
        urls = urls[:limit]
    log(f"  {len(urls)} páginas")

    def one(url: str) -> dict[str, Any] | None:
        html = get_text(url, timeout=30)
        if not html:
            return None
        blocks = jsonld_blocks(html)
        app = next((b for b in blocks if b.get("@type") == "SoftwareApplication"), None)
        if not app:
            return None
        parts = [p for p in urlparse(url).path.split("/") if p]
        owner = parts[0] if parts else ""
        repo = parts[1] if len(parts) > 1 else ""
        skill = "/".join(parts[2:]) if len(parts) > 2 else clean(app.get("name"))
        installs = (app.get("interactionStatistic") or {}).get("userInteractionCount")
        install = ""
        m = re.search(r"npx skills add https://github\.com/[A-Za-z0-9_.\-/]+ --skill [A-Za-z0-9_.\-]+", html)
        if m:
            install = m.group(0)
        elif owner and repo:
            install = f"npx skills add {owner}/{repo}"
        return make_record(
            nome=app.get("name") or skill,
            descricao=app.get("description") or meta_description(html),
            autor=(app.get("publisher") or {}).get("name") or owner,
            repo=f"https://github.com/{owner}/{repo}" if owner and repo else "",
            caminho=skill,
            url=url,
            plataforma="skills.sh",
            categoria="Desenvolvimento",
            instalacoes=installs,
            acesso="Grátis",
            instalacao=install,
            fontes=[{"plataforma": "skills.sh", "url": url}],
        )

    out: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = {ex.submit(one, u): u for u in urls}
        for i, fut in enumerate(as_completed(futures), 1):
            rec = fut.result()
            if rec:
                out.append(rec)
            if i % 500 == 0:
                log(f"  {i}/{len(urls)} páginas")
    return out


def import_mdskills(limit: int = 0, workers: int = 6) -> list[dict[str, Any]]:
    log("mdskills.ai: lendo sitemap…")
    text = get_text("https://www.mdskills.ai/sitemap.xml", timeout=60)
    if not text:
        return []
    urls = re.findall(r"<loc>(.*?)</loc>", text)
    # apenas a versão em inglês, sem prefixo de locale
    skill_urls = sorted({
        u for u in urls
        if re.search(r"https://www\.mdskills\.ai/skills/[^/?#]+$", u)
    })
    if limit:
        skill_urls = skill_urls[:limit]
    log(f"  {len(skill_urls)} skills únicas")

    def one(url: str) -> dict[str, Any] | None:
        html = get_text(url, timeout=30)
        if not html:
            return None
        blocks = jsonld_blocks(html)
        app = next((b for b in blocks if b.get("@type") == "SoftwareApplication"), None)
        src = next((b for b in blocks if b.get("@type") == "SoftwareSourceCode"), None)
        if not app:
            return None
        repo, path = parse_github((src or {}).get("codeRepository") or "")
        author = (app.get("author") or {}).get("name") or (app.get("brand") or {}).get("name") or ""
        slug = url.rstrip("/").split("/")[-1]
        return make_record(
            nome=re.sub(r":\s*AI Agent Skill$", "", clean(app.get("name")), flags=re.I),
            descricao=app.get("description") or meta_description(html),
            autor=author,
            repo=repo_url(repo),
            caminho=path or "",
            url=url,
            plataforma="mdskills.ai",
            categoria=app.get("applicationCategory") or (src or {}).get("programmingLanguage") or "",
            licenca=app.get("license") or (src or {}).get("license") or "",
            instalacoes=None,
            acesso="Grátis",
            instalacao=f"npx mdskills install {author}/{slug}" if author else "",
            atualizado=app.get("dateModified") or "",
            fontes=[{"plataforma": "mdskills.ai", "url": url}],
        )

    out: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for i, rec in enumerate(ex.map(one, skill_urls), 1):
            if rec:
                out.append(rec)
            if i % 200 == 0:
                log(f"  {i}/{len(skill_urls)} páginas")
    return out


def import_claudskills(limit: int = 0, workers: int = 6) -> list[dict[str, Any]]:
    log("ClaudSkills: lendo sitemap…")
    text = get_text("https://claudskills.com/sitemap-skills-part-1.xml", timeout=30)
    if not text:
        return []
    urls = re.findall(r"<loc>(.*?)</loc>", text)
    if limit:
        urls = urls[:limit]
    log(f"  {len(urls)} páginas")

    def one(url: str) -> dict[str, Any] | None:
        html = get_text(url, timeout=30)
        if not html:
            return None
        blocks = jsonld_blocks(html)
        app = next((b for b in blocks if b.get("@type") == "SoftwareApplication"), None)
        if not app:
            return None
        crumb = next((b for b in blocks if b.get("@type") == "BreadcrumbList"), None)
        category = ""
        if crumb:
            for item in crumb.get("itemListElement") or []:
                if item.get("position") == 2:
                    category = item.get("name") or ""
                    break
        gh = first_github(html)
        repo, path = parse_github(gh)
        slug = url.rstrip("/").split("/")[-1]
        return make_record(
            nome=app.get("name") or slug,
            descricao=app.get("description") or meta_description(html),
            autor=(app.get("author") or {}).get("name") or "",
            repo=repo_url(repo),
            caminho=path or "",
            url=url,
            plataforma="ClaudSkills",
            categoria=category,
            acesso="Grátis",
            instalacao=f"curl -fsSL {url.rstrip('/')}/SKILL.md -o ~/.claude/skills/{norm_name(app.get('name') or slug)}/SKILL.md",
            fontes=[{"plataforma": "ClaudSkills", "url": url}],
        )

    out: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for i, rec in enumerate(ex.map(one, urls), 1):
            if rec:
                out.append(rec)
            if i % 200 == 0:
                log(f"  {i}/{len(urls)} páginas")
    return out


# ---------------------------------------------------------------------------
# Acesso pago: confere o repositório oficial
# ---------------------------------------------------------------------------

def github_api(path: str) -> dict[str, Any] | None:
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    r = get(f"https://api.github.com{path}", headers=headers, timeout=20)
    if r is None:
        return None
    if r.status_code == 404:
        return {"_status": 404}
    if r.status_code != 200:
        return {"_status": r.status_code}
    try:
        return r.json()
    except Exception:
        return None


def verify_access(rec: dict[str, Any]) -> None:
    """Só roda para registros marcados como pagos/freemium."""
    if rec.get("acesso") not in ("Pago", "Freemium"):
        rec["acesso_verificado"] = rec.get("acesso") or "Grátis"
        return
    repo = canonical_repo(rec.get("repo"))
    if not repo:
        rec["acesso_verificado"] = "Não verificado"
        rec["obs_acesso"] = "Repositório oficial não informado pela plataforma."
        return
    if repo in ACCESS_CACHE:
        cached = ACCESS_CACHE[repo]
    else:
        meta = github_api(f"/repos/{repo}")
        if meta and meta.get("_status") == 404:
            cached = {"publico": False, "licenca": "", "status": 404}
        elif meta and meta.get("full_name"):
            lic = github_api(f"/repos/{repo}/license") or {}
            cached = {
                "publico": not meta.get("private", False),
                "licenca": (lic.get("license") or {}).get("spdx_id") or "",
                "status": 200,
                "html_url": meta.get("html_url") or repo_url(repo),
            }
        else:
            cached = {"publico": None, "licenca": "", "status": (meta or {}).get("_status")}
        ACCESS_CACHE[repo] = cached
        ACCESS_CACHE_PATH.write_text(json.dumps(ACCESS_CACHE, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(0.2)
    if cached.get("publico") is True:
        lic = cached.get("licenca") or "sem licença explícita"
        rec["acesso_verificado"] = "Grátis no repo oficial"
        rec["obs_acesso"] = f"Repositório público ({lic}). A plataforma pode cobrar por instalação/auditoria."
    elif cached.get("publico") is False:
        rec["acesso_verificado"] = "Pago"
        rec["obs_acesso"] = "Repositório oficial não é público; a cobrança parece real."
    else:
        rec["acesso_verificado"] = "Não verificado"
        rec["obs_acesso"] = f"Não foi possível consultar o repositório (HTTP {cached.get('status')})."


def export_index(records: list[dict[str, Any]], stamp: str, stats: dict[str, Any]) -> None:
    """Índice compacto para a página (arrays em vez de objetos repetidos)."""
    campos = [
        "nome", "descricao", "autor", "categoria", "plataformas", "acesso",
        "acesso_verificado", "obs_acesso", "repo", "url", "instalacao",
        "instalacoes", "risco", "atualizado",
    ]
    rows = []
    for rec in records:
        row = [
            rec.get("nome") or "",
            clean(rec.get("descricao"), 220),
            rec.get("autor") or "",
            rec.get("categoria") or "Geral",
            rec.get("plataformas") or [],
            rec.get("acesso") or "Grátis",
            rec.get("acesso_verificado") or "",
            rec.get("obs_acesso") or "",
            rec.get("repo") or "",
            rec.get("url") or "",
            rec.get("instalacao") or "",
            rec.get("instalacoes"),
            rec.get("risco") or "",
            rec.get("atualizado") or "",
        ]
        rows.append(row)
    payload = {
        "gerado_em": stamp,
        "total": len(rows),
        "campos": campos,
        "estatisticas": {
            "brutos": stats.get("brutos"),
            "duplicados_removidos": stats.get("duplicados_removidos"),
            "grupos_com_varias_fontes": stats.get("grupos_com_varias_fontes"),
        },
        "skills": rows,
    }
    (DATA / "skills-index.json").write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    size = (DATA / "skills-index.json").stat().st_size
    log(f"data/skills-index.json: {len(rows)} skills · {size/1024/1024:.1f} MB")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["skillstore", "skillssh", "mdskills", "claudskills", "all"], default="all")
    ap.add_argument("--limit", type=int, default=0, help="limite por fonte, para testes")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--no-verify", action="store_true")
    ap.add_argument("--rededupe", action="store_true", help="reprocessa data/skills.json sem baixar as fontes")
    args = ap.parse_args()

    if args.rededupe:
        payload = json.loads((DATA / "skills.json").read_text(encoding="utf-8"))
        records = payload.get("skills") or []
        original_brutos = int((payload.get("estatisticas") or {}).get("brutos") or len(records))
        for rec in records:
            rec["categoria"] = norm_category(rec.get("categoria"))
        log(f"Rededuplicando {len(records)} registros existentes…")
    else:
        records = []
        if args.source in ("skillstore", "all"):
            records += import_skillstore(args.limit)
        if args.source in ("skillssh", "all"):
            records += import_skills_sh(args.limit, args.workers)
        if args.source in ("mdskills", "all"):
            records += import_mdskills(args.limit, max(2, args.workers // 2))
        if args.source in ("claudskills", "all"):
            records += import_claudskills(args.limit, max(2, args.workers // 2))

    log(f"Brutos: {len(records)}")
    unique, stats = dedupe(records)
    if args.rededupe:
        stats["brutos"] = original_brutos
        stats["duplicados_removidos"] = original_brutos - len(unique)
        stats["registros_reprocessados"] = len(records)
    log(f"Únicos: {len(unique)} · duplicados removidos: {stats['duplicados_removidos']}")

    if not args.no_verify:
        paid = [r for r in unique if r.get("acesso") in ("Pago", "Freemium")]
        if paid:
            log(f"Verificando acesso de {len(paid)} skills pagas/freemium…")
            for r in paid:
                verify_access(r)
        else:
            log("Nenhuma skill marcada como paga/freemium; verificação de acesso não necessária.")

    stamp = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    payload = {
        "gerado_em": stamp,
        "total": len(unique),
        "estatisticas": stats,
        "skills": unique,
    }
    (DATA / "skills.json").write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    log(f"data/skills.json: {len(unique)} skills")
    export_index(unique, stamp, stats)

    fields = ["id", "nome", "descricao", "autor", "repo", "caminho", "url", "plataforma", "categoria", "licenca", "idiomas", "instalacoes", "risco", "acesso", "acesso_verificado", "obs_acesso", "instalacao", "atualizado", "plataformas"]
    with (DATA / "skills.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for rec in unique:
            row = dict(rec)
            row["idiomas"] = "; ".join(rec.get("idiomas") or [])
            row["plataformas"] = "; ".join(rec.get("plataformas") or [])
            w.writerow(row)
    log("data/skills.csv: ok")

    report = {
        "gerado_em": stamp,
        "total": len(unique),
        **stats,
        "categorias": dict(Counter(r["categoria"] for r in unique).most_common()),
        "acesso": dict(Counter(r.get("acesso") for r in unique).most_common()),
        "acesso_verificado": dict(Counter(r.get("acesso_verificado") for r in unique if r.get("acesso_verificado")).most_common()),
    }
    (DATA / "import-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    log(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
