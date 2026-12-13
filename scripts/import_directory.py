#!/usr/bin/env python3
"""Importa o diretório leve do Skills Directory.

O site não expõe uma API pública, mas as páginas de autor listam os cards com
nome, descrição, tags e nota de segurança. Cada página traz até 50 skills e a
paginação fica em `?page=N`. O script baixa o payload RSC (mais leve que o HTML
completo), extrai os cards, deduplica contra o catálogo rico existente e gera
shards por letra para a página `diretorio.html`.

Uso:
  python scripts/import_directory.py --limit-authors 20
  python scripts/import_directory.py --workers 24
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
import random
import re
import sys
import threading
import time
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

import requests

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = DATA / "directory"
CACHE = ROOT / ".cache" / "directory"
for path in (DATA, OUT, CACHE):
    path.mkdir(parents=True, exist_ok=True)

BASE = "https://www.skillsdirectory.com"
UA = (
    "SkillsCatalog/1.0 (+https://github.com/Tenentedoexercitodeproplayersemjogos/"
    "plataformas-de-skills)"
)
HEADERS_RSC = {
    "User-Agent": UA,
    "Accept": "text/x-component",
    "RSC": "1",
    "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
}
HEADERS_HTML = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
}
PAGE_SIZE = 50

CATEGORY_MAP = {
    "ai-agents": "IA / Agentes",
    "ai": "IA / Agentes",
    "ml": "IA / Agentes",
    "llm": "IA / Agentes",
    "agent": "IA / Agentes",
    "agents": "IA / Agentes",
    "mcp": "IA / Agentes",
    "claude": "IA / Agentes",
    "claude-code": "IA / Agentes",
    "anthropic": "IA / Agentes",
    "openai": "IA / Agentes",
    "gpt": "IA / Agentes",
    "prompt": "IA / Agentes",
    "rag": "IA / Agentes",
    "development": "Desenvolvimento",
    "coding": "Desenvolvimento",
    "code-quality": "Desenvolvimento",
    "template": "Desenvolvimento",
    "templates": "Desenvolvimento",
    "api": "Desenvolvimento",
    "cli": "Desenvolvimento",
    "sdk": "Desenvolvimento",
    "git": "Desenvolvimento",
    "github": "Desenvolvimento",
    "python": "Desenvolvimento",
    "typescript": "Desenvolvimento",
    "javascript": "Desenvolvimento",
    "react": "Desenvolvimento",
    "node": "Desenvolvimento",
    "rust": "Desenvolvimento",
    "go": "Desenvolvimento",
    "devops": "DevOps",
    "cloud": "DevOps",
    "docker": "DevOps",
    "kubernetes": "DevOps",
    "terraform": "DevOps",
    "aws": "DevOps",
    "azure": "DevOps",
    "gcp": "DevOps",
    "testing": "Testes",
    "test": "Testes",
    "tests": "Testes",
    "qa": "Testes",
    "security": "Segurança",
    "auth": "Segurança",
    "data": "Dados",
    "data-ai": "Dados",
    "analytics": "Dados",
    "database": "Dados",
    "databases": "Dados",
    "sql": "Dados",
    "csv": "Dados",
    "design": "Design",
    "ui": "Design",
    "ux": "Design",
    "frontend": "Design",
    "css": "Design",
    "productivity": "Produtividade",
    "office": "Produtividade",
    "excel": "Produtividade",
    "writing": "Escrita",
    "documentation": "Documentação",
    "docs": "Documentação",
    "marketing": "Marketing",
    "sales": "Vendas",
    "research": "Pesquisa",
    "science": "Pesquisa",
    "finance": "Negócios",
    "business": "Negócios",
    "payments": "Negócios",
    "legal": "Jurídico",
    "compliance": "Jurídico",
    "content": "Conteúdo",
    "media": "Conteúdo",
    "video": "Conteúdo",
    "image": "Conteúdo",
    "audio": "Conteúdo",
    "communication": "Comunicação",
    "product": "Produto",
    "mobile": "Mobile",
    "android": "Mobile",
    "ios": "Mobile",
    "backend": "Backend",
    "web3": "Web3",
    "blockchain": "Web3",
    "solidity": "Web3",
    "tools": "Ferramentas",
    "integration": "Integração",
    "automation": "Automação",
    "other": "Outros",
    "uncategorized": "Outros",
}

_local = threading.local()


def log(message: str) -> None:
    print(message, flush=True)


def session(headers: dict[str, str]) -> requests.Session:
    key = "rsc" if headers is HEADERS_RSC else "html"
    if not hasattr(_local, key):
        s = requests.Session()
        s.headers.update(headers)
        setattr(_local, key, s)
    return getattr(_local, key)


def clean(value: object, limit: int | None = None) -> str:
    text = "" if value is None else str(value)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    if limit and len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text


def norm_name(value: object) -> str:
    text = unicodedata.normalize("NFKD", clean(value)).encode("ascii", "ignore").decode()
    text = text.lower().replace("_", "-").replace(" ", "-")
    text = re.sub(r"[^a-z0-9-]+", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return text


def norm_category(value: object) -> str:
    key = clean(value).lower()
    if not key:
        return "Geral"
    return CATEGORY_MAP.get(key, "Geral")


CATEGORY_RULES = [
    ("Segurança", re.compile(r"\b(?:security|vulnerab\w*|pentest\w*|owasp|malware|encrypt\w*|credential\w*|cve|exploit\w*|threat\w*|xss|csrf|secrets?)\b", re.I)),
    ("Testes", re.compile(r"\b(?:tests?|testing|pytest|jest|playwright|cypress|e2e|qa|assert\w*|unittest|coverage)\b", re.I)),
    ("Dados", re.compile(r"\b(?:sql|database|postgres\w*|sqlite|mysql|mongodb|dataset\w*|analytics|pandas|etl|parquet|csv|dataframe|warehouse|bigquery)\b", re.I)),
    ("DevOps", re.compile(r"\b(?:docker|kubernetes|terraform|deploy\w*|ci/cd|aws|azure|gcp|nginx|helm|ansible|devops|cloudflare|vercel)\b", re.I)),
    ("Design", re.compile(r"\b(?:figma|ui|ux|css|tailwind|accessib\w*|wcag|aria|layout|typography|color|design)\b", re.I)),
    ("Documentação", re.compile(r"\b(?:documentation|readme|docs|docstring|changelog|mkdocs|docusaurus)\b", re.I)),
    ("Escrita", re.compile(r"\b(?:writing|write|blog|copywriting|article|editorial|newsletter|storytelling)\b", re.I)),
    ("Pesquisa", re.compile(r"\b(?:research|arxiv|paper|literature|academic|thesis|scholar\w*|survey)\b", re.I)),
    ("Marketing", re.compile(r"\b(?:marketing|seo|ads|advertis\w*|campaign|social media|newsletter|branding)\b", re.I)),
    ("Vendas", re.compile(r"\b(?:sales|crm|leads?|prospect\w*|pipeline|revenue)\b", re.I)),
    ("Negócios", re.compile(r"\b(?:finance\w*|invoice|accounting|tax|taxes|business|payments?|stripe|budget|payroll|billing)\b", re.I)),
    ("Jurídico", re.compile(r"\b(?:legal|contract\w*|gdpr|compliance|license|licensing|copyright|privacy)\b", re.I)),
    ("Produtividade", re.compile(r"\b(?:productivity|notion|calendar|emails?|todo|tasks?|sheets?|excel|slack|spreadsheet)\b", re.I)),
    ("Conteúdo", re.compile(r"\b(?:video|image|audio|ffmpeg|remotion|youtube|podcast|thumbnail|animation|subtitles?)\b", re.I)),
    ("Mobile", re.compile(r"\b(?:android|ios|swift|kotlin|flutter|react native|mobile app)\b", re.I)),
    ("Web3", re.compile(r"\b(?:blockchain|ethereum|solidity|web3|nft|defi|crypto\w*)\b", re.I)),
    ("IA / Agentes", re.compile(r"\b(?:llm|prompts?|agents?|mcp|rag|embedding\w*|langchain|openai|anthropic|claude|gpt|model context)\b", re.I)),
    ("Desenvolvimento", re.compile(r"\b(?:code|coding|refactor\w*|api|react|python|typescript|javascript|git|github|bugs?|sdk|cli|rails|django|node|frontend|backend)\b", re.I)),
]


def categorize(tag: object, name: object, desc: object) -> str:
    key = clean(tag).lower()
    mapped = CATEGORY_MAP.get(key)
    if mapped and mapped != "IA / Agentes":
        return mapped
    text = f"{clean(name)} {clean(desc)}"
    for category, pattern in CATEGORY_RULES:
        if pattern.search(text):
            return category
    return mapped or "Geral"


def desc_signature(name: object, desc: object) -> str:
    normalized_name = norm_name(name)
    normalized_desc = (
        unicodedata.normalize("NFKD", clean(desc)).encode("ascii", "ignore").decode().lower()
    )
    normalized_desc = re.sub(r"[^a-z0-9]+", " ", normalized_desc).strip()
    if len(normalized_name) < 3 or len(normalized_desc) < 60:
        return ""
    digest = hashlib.sha1(normalized_desc[:200].encode("utf-8")).hexdigest()[:16]
    return f"{normalized_name}::{digest}"


def github_owner(repo: str | None) -> str:
    if not repo:
        return ""
    m = re.match(r"https?://github\.com/([^/?#]+)/", repo, re.I)
    return m.group(1).lower() if m else ""


def fetch(url: str, headers: dict[str, str], timeout: int = 40, retries: int = 3) -> str | None:
    last: Exception | None = None
    for attempt in range(retries):
        try:
            r = session(headers).get(url, timeout=timeout)
            if r.status_code == 200:
                return r.content.decode("utf-8", "replace")
            if r.status_code == 404:
                return None
            if r.status_code in (429, 500, 502, 503, 504):
                wait = r.headers.get("Retry-After")
                try:
                    delay = float(wait) if wait else min(30, 2 ** attempt * 2)
                except ValueError:
                    delay = min(30, 2 ** attempt * 2)
                time.sleep(delay)
                continue
            return None
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(1 + attempt)
    if last:
        log(f"  ! falha {url}: {last}")
    return None


def author_slugs() -> list[str]:
    text = fetch(f"{BASE}/sitemaps/authors.xml", HEADERS_HTML, timeout=90)
    if not text:
        raise RuntimeError("não foi possível ler o sitemap de autores")
    urls = re.findall(r"<loc>(.*?)</loc>", text)
    slugs = []
    for url in urls:
        path = urlparse(url).path.rstrip("/")
        if "/authors/" not in path:
            continue
        slug = unquote(path.split("/authors/", 1)[1].strip("/"))
        if slug:
            slugs.append(slug)
    return sorted(dict.fromkeys(slugs))


ANCHOR_RSC = re.compile(r'"href":"/skills/([^"]+)"')
NAME_RSC = re.compile(r'truncate text-title text-primary","children":"((?:[^"\\]|\\.)*)"')
DESC_RSC = re.compile(r'line-clamp-2 text-ui text-subtle","children":"((?:[^"\\]|\\.)*)"')
GRADE_RSC = re.compile(r'"title":"Security grade ([A-F])"')
CHIP_RSC = re.compile(r'rounded-chip[^"]*","children":"((?:[^"\\]|\\.)*)"')
COUNT_RSC = re.compile(r'([\d.,]+)\s+skills?\b')

CARD_HTML = re.compile(r'<a[^>]+href="/skills/([^"]+)"[^>]*>(.*?)</li>', re.S)
NAME_HTML = re.compile(r'<span class="truncate text-title text-primary">(.*?)</span>', re.S)
DESC_HTML = re.compile(r'<span class="mt-1 line-clamp-2 text-ui text-subtle">(.*?)</span>', re.S)
GRADE_HTML = re.compile(r'title="Security grade ([A-F])"')
CHIP_HTML = re.compile(r'class="inline-flex items-center gap-1\.5 rounded-chip[^"]*">(.*?)</span>', re.S)


def unquote_json(value: str) -> str:
    try:
        return json.loads('"' + value + '"')
    except json.JSONDecodeError:
        return value


def parse_rsc(payload: str, author: str) -> list[dict[str, str]]:
    anchors = [(m.start(), m.group(1)) for m in ANCHOR_RSC.finditer(payload)]
    items: list[dict[str, str]] = []
    seen: set[str] = set()
    for index, (pos, slug) in enumerate(anchors):
        if slug in seen:
            continue
        end = anchors[index + 1][0] if index + 1 < len(anchors) else len(payload)
        segment = payload[pos:end]
        name_match = NAME_RSC.search(segment)
        desc_match = DESC_RSC.search(segment)
        if not name_match or not desc_match:
            continue
        name = clean(unquote_json(name_match.group(1)))
        desc = clean(unquote_json(desc_match.group(1)), 260)
        if not name or not desc:
            continue
        grade_match = GRADE_RSC.search(segment)
        chip_match = CHIP_RSC.search(segment)
        items.append(
            {
                "slug": slug,
                "nome": name,
                "descricao": desc,
                "autor": author,
                "categoria": categorize(
                    unquote_json(chip_match.group(1)) if chip_match else "", name, desc
                ),
                "grade": grade_match.group(1) if grade_match else "",
            }
        )
        seen.add(slug)
    return items


def parse_html(payload: str, author: str) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    seen: set[str] = set()
    for slug, blob in CARD_HTML.findall(payload):
        if slug in seen:
            continue
        name_match = NAME_HTML.search(blob)
        desc_match = DESC_HTML.search(blob)
        if not name_match or not desc_match:
            continue
        name = clean(name_match.group(1))
        desc = clean(desc_match.group(1), 260)
        if not name or not desc:
            continue
        grade_match = GRADE_HTML.search(blob)
        chip_match = CHIP_HTML.search(blob)
        items.append(
            {
                "slug": slug,
                "nome": name,
                "descricao": desc,
                "autor": author,
                "categoria": categorize(
                    clean(chip_match.group(1)) if chip_match else "", name, desc
                ),
                "grade": grade_match.group(1) if grade_match else "",
            }
        )
        seen.add(slug)
    return items


def declared_count(payload: str) -> int:
    match = COUNT_RSC.search(payload)
    if not match:
        return 0
    return int(re.sub(r"[.,]", "", match.group(1)))


def cache_path(author: str, page: int) -> Path:
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", author)
    return CACHE / f"{safe}-{page}.html"


def fetch_page(author: str, page: int, use_cache: bool) -> tuple[list[dict[str, str]], int]:
    cached = cache_path(author, page)
    if use_cache and cached.exists():
        payload = cached.read_text(encoding="utf-8", errors="replace")
    else:
        url = f"{BASE}/authors/{quote(author)}"
        if page > 1:
            url += f"?page={page}"
        payload = fetch(url, HEADERS_RSC)
        if payload is None:
            return [], 0
        if use_cache:
            cached.write_text(payload, encoding="utf-8")
    count = declared_count(payload) if page == 1 else 0
    if '"href":"/skills/' in payload:
        items = parse_rsc(payload, author)
    else:
        items = parse_html(payload, author)
    # fallback: o servidor pode devolver HTML mesmo com o cabeçalho RSC
    if not items and "<a " in payload:
        items = parse_html(payload, author)
    return items, count


def fetch_author(author: str, use_cache: bool = False) -> tuple[list[dict[str, str]], int, int, bool]:
    first, count = fetch_page(author, 1, use_cache)
    if not first and count == 0:
        return [], 0, 0, True
    pages = max(1, math.ceil(count / PAGE_SIZE)) if count else 1
    items = list(first)
    seen = {item["slug"] for item in items}
    fetched = 1
    complete = True
    for page in range(2, pages + 1):
        more, _ = fetch_page(author, page, use_cache)
        fetched += 1
        if not more:
            complete = fetched >= pages
            break
        for item in more:
            if item["slug"] not in seen:
                seen.add(item["slug"])
                items.append(item)
    return items, count, fetched, complete


def load_rich_keys() -> tuple[set[str], set[str], set[str], int]:
    path = DATA / "skills.json"
    if not path.exists():
        log("Catálogo rico não encontrado; seguindo sem deduplicar contra ele.")
        return set(), set(), set(), 0
    payload = json.loads(path.read_text(encoding="utf-8"))
    skills = payload.get("skills") or []
    slugs: set[str] = set()
    author_names: set[str] = set()
    signatures: set[str] = set()
    for rec in skills:
        name = norm_name(rec.get("nome"))
        if not name:
            continue
        owner = github_owner(rec.get("repo"))
        author = norm_name(rec.get("autor"))
        for candidate in {owner, author}:
            if candidate:
                author_names.add(f"{candidate}::{name}")
        if owner:
            slugs.add(f"{owner}-{name}")
        sig = desc_signature(rec.get("nome"), rec.get("descricao"))
        if sig:
            signatures.add(sig)
    return slugs, author_names, signatures, len(skills)


def shard_key(name: str) -> str:
    normalized = norm_name(name)
    first = normalized[:1]
    return first if first and "a" <= first <= "z" else "_"


SHARD_LABELS = {"_": "0–9 / outros"}


def write_outputs(records: list[dict[str, str]], stats: dict[str, object], stamp: str) -> None:
    rows: list[list[str]] = []
    for rec in records:
        rows.append(
            [
                rec["nome"],
                clean(rec["descricao"], 220),
                rec["autor"],
                rec["categoria"],
                rec["grade"],
                rec["slug"],
            ]
        )
    rows.sort(key=lambda row: (norm_name(row[0]), row[0].casefold(), row[1].casefold()))

    groups: dict[str, list[list[str]]] = defaultdict(list)
    for row in rows:
        groups[shard_key(row[0])].append(row)

    categories = [cat for cat, _ in Counter(row[3] for row in rows).most_common()]
    category_id = {cat: index for index, cat in enumerate(categories)}
    search_rows = [
        [row[0], row[5], row[2], category_id[row[3]], row[4]] for row in rows
    ]

    shards = []
    for key in sorted(groups):
        items = groups[key]
        path = OUT / f"{key}.json"
        path.write_text(
            json.dumps({"total": len(items), "items": items}, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )
        shards.append(
            {
                "id": key,
                "label": SHARD_LABELS.get(key, key.upper()),
                "count": len(items),
                "file": f"data/directory/{key}.json",
                "bytes": path.stat().st_size,
            }
        )

    search_path = OUT / "search.json"
    search_path.write_text(
        json.dumps(
            {"campos": ["nome", "slug", "autor", "cat", "grade"], "categorias": categories, "items": search_rows},
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )

    manifest = {
        "gerado_em": stamp,
        "total": len(rows),
        "campos": ["nome", "descricao", "autor", "categoria", "grade", "slug"],
        "fonte": "Skills Directory",
        "base": "https://www.skillsdirectory.com",
        "shards": shards,
        "busca": {
            "arquivo": "data/directory/search.json",
            "bytes": search_path.stat().st_size,
            "campos": ["nome", "slug", "autor", "cat", "grade"],
        },
        "categorias": dict(Counter(row[3] for row in rows).most_common()),
        "grades": dict(Counter(row[4] or "sem nota" for row in rows).most_common()),
        **stats,
    }
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    shard_bytes = sum(shard["bytes"] for shard in shards)
    report = {
        "gerado_em": stamp,
        **stats,
        "total": len(rows),
        "shards": len(shards),
        "tamanho_shards_mb": round(shard_bytes / 1024 / 1024, 1),
        "tamanho_busca_mb": round(search_path.stat().st_size / 1024 / 1024, 1),
        "categorias": manifest["categorias"],
        "grades": manifest["grades"],
    }
    (DATA / "directory-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    log(
        f"data/directory: {len(rows)} skills · {len(shards)} shards · "
        f"{shard_bytes / 1024 / 1024:.1f} MB · busca {search_path.stat().st_size / 1024 / 1024:.1f} MB"
    )
    log(json.dumps(report, ensure_ascii=False, indent=2)[:1800])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit-authors", type=int, default=0, help="amostra para teste")
    ap.add_argument("--sample", type=int, default=0, help="amostra aleatória de autores")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--cache", action="store_true", help="cache local das páginas (só para testes)")
    ap.add_argument("--no-dedupe", action="store_true")
    args = ap.parse_args()

    stamp = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    log("Lendo sitemap de autores…")
    authors = author_slugs()
    log(f"  {len(authors)} autores")
    if args.sample:
        random.seed(args.seed)
        authors = random.sample(authors, min(args.sample, len(authors)))
        log(f"  amostra aleatória: {len(authors)} autores")
    if args.limit_authors:
        authors = authors[: args.limit_authors]
        log(f"  amostra: {len(authors)} autores")

    rich_slugs: set[str] = set()
    rich_names: set[str] = set()
    rich_sigs: set[str] = set()
    rich_total = 0
    if not args.no_dedupe:
        rich_slugs, rich_names, rich_sigs, rich_total = load_rich_keys()
        log(f"  deduplicando contra {rich_total} skills ricas")

    records: list[dict[str, str]] = []
    pages_total = 0
    declared_total = 0
    authors_ok = 0
    failed_authors = 0
    incomplete = 0
    empty_authors: list[str] = []
    started = time.time()
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(fetch_author, author, args.cache): author for author in authors}
        for done, future in enumerate(as_completed(futures), 1):
            author = futures[future]
            try:
                items, declared, pages, complete = future.result()
            except Exception as exc:  # noqa: BLE001
                log(f"  ! autor {author}: {exc}")
                del futures[future]
                continue
            del futures[future]
            pages_total += pages
            declared_total += declared
            if not complete:
                incomplete += 1
            if items:
                authors_ok += 1
                records.extend(items)
            else:
                failed_authors += 1
                empty_authors.append(author)
            if done % 100 == 0 or done == len(authors):
                elapsed = time.time() - started
                rate = done / elapsed if elapsed else 0
                eta = (len(authors) - done) / rate / 60 if rate else 0
                log(
                    f"  {done}/{len(authors)} autores · {len(records)} cards · "
                    f"{rate:.1f} autores/s · ETA {eta:.0f} min"
                )

    if empty_authors:
        log(f"Repetindo {len(empty_authors)} autores sem cards…")
        time.sleep(5)
        recovered = 0
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda a: (a, fetch_author(a, args.cache)), empty_authors))
        for author, (items, declared, pages, complete) in results:
            pages_total += pages
            declared_total += declared
            if items:
                recovered += 1
                authors_ok += 1
                records.extend(items)
        log(f"  recuperados: {recovered}/{len(empty_authors)}")
        failed_authors = len(empty_authors) - recovered

    log(f"Cards brutos: {len(records)} · páginas: {pages_total} · declarado: {declared_total}")

    kept: list[dict[str, str]] = []
    seen_slugs: set[str] = set()
    seen_names: set[str] = set()
    seen_sigs: set[str] = set()
    skipped = 0
    for rec in records:
        slug = rec["slug"].lower()
        if slug in seen_slugs:
            skipped += 1
            continue
        seen_slugs.add(slug)
        name = norm_name(rec["nome"])
        author = norm_name(rec["autor"])
        if not name:
            skipped += 1
            continue
        if name_author := f"{author}::{name}":
            if name_author in seen_names:
                skipped += 1
                continue
            seen_names.add(name_author)
        if not args.no_dedupe and (
            slug in rich_slugs or f"{author}::{name}" in rich_names
        ):
            skipped += 1
            continue
        sig = desc_signature(rec["nome"], rec["descricao"])
        if sig:
            if sig in seen_sigs:
                skipped += 1
                continue
            if not args.no_dedupe and sig in rich_sigs:
                skipped += 1
                continue
            seen_sigs.add(sig)
        kept.append(rec)

    log(f"Após deduplicação: {len(kept)} · ignorados: {skipped}")
    stats = {
        "autores": len(authors),
        "autores_com_skills": authors_ok,
        "autores_vazios": len(authors) - authors_ok,
        "autores_falhos": failed_authors,
        "incompletos": incomplete,
        "paginas": pages_total,
        "declarado": declared_total,
        "brutos": len(records),
        "ignorados_duplicados": skipped,
        "catalogo_rico_comparado": rich_total,
        "segundos": round(time.time() - started, 1),
    }
    write_outputs(kept, stats, stamp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
