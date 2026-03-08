"""
Guardian MCP Server
Hämtar nyheter från The Guardian API och föreslår pedagogisk användning.
"""

import os
import json
from datetime import datetime, timedelta
from typing import Optional

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("guardian-news")

GUARDIAN_API_KEY = os.environ.get("GUARDIAN_API_KEY", "")
GUARDIAN_BASE_URL = "https://content.guardianapis.com"

SECTIONS = {
    "world": "Världsnyheter",
    "politics": "Politik",
    "education": "Utbildning",
    "environment": "Miljö och klimat",
    "business": "Ekonomi",
    "technology": "Teknik",
    "science": "Vetenskap",
    "society": "Samhälle",
    "global-development": "Global utveckling",
    "law": "Juridik",
    "media": "Media",
    "uk-news": "UK-nyheter",
    "us-news": "USA-nyheter",
    "australia-news": "Australien-nyheter",
    "europe": "Europa",
}


async def _fetch_guardian(endpoint: str, params: dict) -> dict:
    """Gör ett API-anrop till Guardian."""
    params["api-key"] = GUARDIAN_API_KEY
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{GUARDIAN_BASE_URL}{endpoint}", params=params)
        resp.raise_for_status()
        return resp.json()


@mcp.tool()
async def search_news(
    category: str,
    query: Optional[str] = None,
    days_back: int = 7,
    limit: int = 10,
) -> str:
    """Sök efter nyheter från The Guardian.

    Args:
        category: Nyhetskategori (t.ex. world, politics, education, environment, business, technology, science, society)
        query: Valfri sökterm för att filtrera artiklar
        days_back: Antal dagar bakåt att söka (default 7)
        limit: Max antal artiklar att returnera (default 10)
    """
    if not GUARDIAN_API_KEY:
        return "Fel: GUARDIAN_API_KEY saknas. Sätt miljövariabeln."

    from_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")

    params = {
        "section": category,
        "from-date": from_date,
        "page-size": min(limit, 50),
        "order-by": "newest",
        "show-fields": "trailText,wordcount,byline",
    }
    if query:
        params["q"] = query

    try:
        data = await _fetch_guardian("/search", params)
    except httpx.HTTPStatusError as e:
        return f"API-fel: {e.response.status_code} - {e.response.text}"

    results = data.get("response", {}).get("results", [])
    if not results:
        section_name = SECTIONS.get(category, category)
        return f"Inga artiklar hittades i kategorin '{section_name}' de senaste {days_back} dagarna."

    output = []
    section_name = SECTIONS.get(category, category)
    output.append(f"## {section_name} - senaste {days_back} dagarna\n")

    for i, article in enumerate(results, 1):
        fields = article.get("fields", {})
        title = article.get("webTitle", "Utan titel")
        url = article.get("webUrl", "")
        date = article.get("webPublicationDate", "")[:10]
        trail = fields.get("trailText", "")
        byline = fields.get("byline", "")

        output.append(f"### {i}. {title}")
        if byline:
            output.append(f"**Av:** {byline}")
        output.append(f"**Datum:** {date}")
        if trail:
            output.append(f"{trail}")
        output.append(f"**Länk:** {url}")
        output.append(f"**ID:** `{article.get('id', '')}`")
        output.append("")

    return "\n".join(output)


@mcp.tool()
async def get_article(article_id: str) -> str:
    """Hämta fulltext för en specifik Guardian-artikel.

    Args:
        article_id: Artikelns ID (t.ex. 'world/2026/mar/08/article-slug')
    """
    if not GUARDIAN_API_KEY:
        return "Fel: GUARDIAN_API_KEY saknas. Sätt miljövariabeln."

    try:
        data = await _fetch_guardian(f"/{article_id}", {
            "show-fields": "bodyText,trailText,byline,wordcount,headline",
        })
    except httpx.HTTPStatusError as e:
        return f"API-fel: {e.response.status_code} - {e.response.text}"

    content = data.get("response", {}).get("content", {})
    if not content:
        return f"Artikeln '{article_id}' hittades inte."

    fields = content.get("fields", {})
    title = content.get("webTitle", "Utan titel")
    url = content.get("webUrl", "")
    date = content.get("webPublicationDate", "")[:10]
    body = fields.get("bodyText", "Ingen text tillgänglig.")
    byline = fields.get("byline", "")
    wordcount = fields.get("wordcount", "?")

    output = [
        f"# {title}",
        f"**Av:** {byline}" if byline else "",
        f"**Datum:** {date} | **Ord:** {wordcount}",
        f"**Länk:** {url}",
        "",
        body,
    ]

    return "\n".join(line for line in output if line or line == "")


@mcp.tool()
async def list_sections() -> str:
    """Lista tillgängliga nyhetskategorier från The Guardian."""
    output = ["## Tillgängliga kategorier\n"]
    for key, name in sorted(SECTIONS.items(), key=lambda x: x[1]):
        output.append(f"- **{key}** - {name}")
    return "\n".join(output)


if __name__ == "__main__":
    mcp.run()
