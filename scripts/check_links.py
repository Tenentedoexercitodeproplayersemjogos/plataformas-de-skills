#!/usr/bin/env python3
"""Verifica os links de plataformas.json e grava status.json.

Uso:
    python3 scripts/check_links.py
    python3 scripts/check_links.py --workers 6 --timeout 15

Estados:
    ok        HTTP 2xx/3xx
    protegido HTTP 401/403/429 (login, bot ou limite)
    erro      demais respostas ou falha de conexão
"""
from __future__ import annotations

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests

ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "plataformas.json"
STATUS_PATH = ROOT / "status.json"
UA = (
    "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36 "
    "plataformas-de-skills-link-check/1.0"
)
PROTECTED = {401, 403, 429}


def check_url(url: str, timeout: int) -> dict[str, Any]:
    headers = {"User-Agent": UA, "Accept": "text/html,application/json,*/*;q=0.8"}
    last_error = ""
    for attempt in range(3):
        try:
            response = requests.head(url, headers=headers, timeout=timeout, allow_redirects=True)
            if response.status_code >= 400:
                response.close()
                response = requests.get(
                    url, headers=headers, timeout=timeout, allow_redirects=True, stream=True
                )
                response.close()
            code = response.status_code
            final = response.url
            if code == 404 and attempt < 2:
                last_error = "HTTP 404"
                time.sleep(1.5)
                continue
            break
        except requests.RequestException as exc:
            last_error = type(exc).__name__
            time.sleep(1.5)
            continue
    else:
        return {"url": url, "http": None, "estado": "erro", "erro": last_error}

    if 200 <= code < 400:
        state = "ok"
    elif code in PROTECTED:
        state = "protegido"
    else:
        state = "erro"
    return {"url": url, "http": code, "estado": state, "final": final}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--timeout", type=int, default=20)
    args = parser.parse_args()

    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    jobs: dict[str, list[str]] = {}
    for item in data:
        urls = []
        for key in ("site", "github", "docs"):
            value = (item.get(key) or "").strip()
            if value and value not in urls:
                urls.append(value)
        jobs[item["id"]] = urls

    results: dict[str, dict[str, Any]] = {item["id"]: {} for item in data}
    seen: dict[str, dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {}
        for item_id, urls in jobs.items():
            for url in urls:
                if url not in seen:
                    futures[pool.submit(check_url, url, args.timeout)] = (item_id, url)
                else:
                    results[item_id][url] = seen[url]
        for future in as_completed(futures):
            item_id, url = futures[future]
            result = future.result()
            seen[url] = result
            results[item_id][url] = result

    checks = [check for entry in results.values() for check in entry.values()]
    summary = {
        "ok": sum(1 for c in checks if c["estado"] == "ok"),
        "protegido": sum(1 for c in checks if c["estado"] == "protegido"),
        "erro": sum(1 for c in checks if c["estado"] == "erro"),
    }
    payload = {
        "verificado_em": datetime.now().astimezone().isoformat(timespec="seconds"),
        "resumo": summary,
        "resultados": results,
    }
    STATUS_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"status.json: {summary['ok']} ok · {summary['protegido']} protegidos · "
        f"{summary['erro']} erros · {len(checks)} URLs"
    )
    for item in data:
        entry = results[item["id"]]
        states = [c["estado"] for c in entry.values()]
        if "erro" in states:
            bad = [f"{urlparse(u).netloc} ({c['http'] or c.get('erro')})" for u, c in entry.items() if c["estado"] == "erro"]
            print(f"  erro: {item['id']}: " + ", ".join(bad))


if __name__ == "__main__":
    main()
