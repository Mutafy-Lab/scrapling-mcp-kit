# Scrapling MCP Kit (BSD-3-Clause)

Self-hosted stealth web scraping & AEO audit MCP server for **Claude Desktop, Cursor, Windsurf, and n8n** — zero per-page SaaS fees.

## Quick Start
```bash
pip install scrapling
python3 server.py
```

## Live Savings Calculator & Commercial Coolify/Docker Kit ($19)
- Interactive config generator & calculator: https://mutafy-lab.github.io/scrapling-mcp/
- Commercial kit (SSE transport, Coolify 1-click compose, domain cache, n8n workflow): https://buy.polar.sh/polar_cl_Nez7A41ty5g0xqqROek8UsXFSZlBZgveAvWw71JXODW

## Tools Included
- `fetch_markdown(url, max_chars)` — stealth fetches URL via Scrapling (with clean fallback) and strips boilerplate to Markdown.
- `audit_aeo(url)` — scores live `Schema.org` JSON-LD, `llms.txt` discovery, canonical, OG tags, and FAQ schema.
