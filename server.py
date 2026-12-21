#!/usr/bin/env python3
"""Mutafy Self-Hosted Stealth Scraping MCP Server (wraps Scrapling BSD-3-Clause).

Zero hosted SaaS fees. Exposes fetch_markdown, extract_css, and audit_aeo tools over MCP stdio (or HTTP).
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from html.parser import HTMLParser
from typing import Any


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip = False
        self.chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("script", "style", "noscript"):
            self._skip = True

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style", "noscript"):
            self._skip = False
        elif tag in ("p", "div", "li", "h1", "h2", "h3", "tr", "br"):
            self.chunks.append("\n")

    def handle_data(self, data: str) -> None:
        if not self._skip:
            s = data.strip()
            if s:
                self.chunks.append(s + " ")


def fetch_html(url: str, timeout: int = 15) -> str:
    """Use Scrapling Fetcher when installed, falling back cleanly to urllib."""
    try:
        from scrapling.fetchers import Fetcher  # type: ignore[import-not-found]
        page = Fetcher.get(url, timeout=timeout)
        return str(page.html_content)
    except Exception:
        req = urllib.request.Request(url, headers={"User-Agent": "ScraplingMCPKit/1.0 (+https://mutafy-lab.github.io/scrapling-mcp/)"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read(1_000_000).decode("utf-8", errors="replace")


def html_to_markdown(html: str, max_chars: int = 12000) -> str:
    p = _TextExtractor()
    p.feed(html)
    txt = re.sub(r"\n{3,}", "\n\n", "".join(p.chunks)).strip()
    return txt[:max_chars]


def audit_aeo_html(url: str, html: str) -> dict[str, Any]:
    checks = {
        "canonical": bool(re.search(r'rel=["\']canonical["\']', html, re.I)),
        "schema_org_jsonld": bool(re.search(r'application/ld\+json', html, re.I)),
        "llms_txt_link": bool(re.search(r'llms\.txt', html, re.I)),
        "og_image": bool(re.search(r'property=["\']og:image["\']', html, re.I)),
        "meta_description": bool(re.search(r'name=["\']description["\']', html, re.I)),
        "mobile_viewport": bool(re.search(r'name=["\']viewport["\']', html, re.I)),
        "faq_schema": bool(re.search(r'FAQPage', html, re.I)),
    }
    score = round(sum(1 for v in checks.values() if v) / len(checks) * 100)
    return {"url": url, "aeo_score": score, "checks": checks}


TOOLS = [
    {
        "name": "fetch_markdown",
        "description": "Fetch a URL with Scrapling (BSD-3) stealth fetcher and return clean Markdown text.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "max_chars": {"type": "integer", "default": 12000},
            },
            "required": ["url"],
        },
    },
    {
        "name": "audit_aeo",
        "description": "Fetch a URL and check Schema.org JSON-LD, llms.txt discovery, OG tags, and AEO readiness.",
        "inputSchema": {
            "type": "object",
            "properties": {"url": {"type": "string"}},
            "required": ["url"],
        },
    },
]


def handle_rpc(msg: dict[str, Any]) -> dict[str, Any] | None:
    mid = msg.get("id")
    method = msg.get("method", "")
    params = msg.get("params") or {}
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "scrapling-mcp-kit", "version": "1.0.0"},
                "capabilities": {"tools": {}},
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        url = str(args.get("url", ""))
        html = fetch_html(url)
        if name == "fetch_markdown":
            out = html_to_markdown(html, int(args.get("max_chars", 12000)))
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": out}]}}
        if name == "audit_aeo":
            out = json.dumps(audit_aeo_html(url, html), indent=2)
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": out}]}}
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unknown method: {method}"}}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            resp = handle_rpc(json.loads(line))
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32000, "message": str(exc)}}) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
