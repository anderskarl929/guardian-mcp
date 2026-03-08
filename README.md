# Guardian News MCP Server

MCP-server som hämtar nyheter från The Guardian API. Designad för att användas med Claude Desktop.

## Verktyg

- **search_news** - Sök nyheter per kategori (world, politics, education, environment, etc.)
- **get_article** - Hämta fulltext för en specifik artikel
- **list_sections** - Visa tillgängliga nyhetskategorier

## Installation

1. Skaffa en gratis API-nyckel från [The Guardian Open Platform](https://open-platform.theguardian.com)

2. Klona repot:
   ```bash
   git clone https://github.com/anderskarl929/guardian-mcp.git
   cd guardian-mcp
   ```

3. Sätt upp Python-miljön:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. Skapa `.env` med din API-nyckel:
   ```bash
   echo "GUARDIAN_API_KEY=din-nyckel-här" > .env
   ```

5. Lägg till i Claude Desktop (`~/.config/Claude/claude_desktop_config.json` på Linux, `~/Library/Application Support/Claude/claude_desktop_config.json` på Mac):
   ```json
   {
     "mcpServers": {
       "guardian-news": {
         "command": "/sökväg/till/guardian-mcp/run.sh",
         "args": []
       }
     }
   }
   ```

6. Starta om Claude Desktop.

## Användning

I Claude Desktop kan du skriva t.ex.:

- "Hämta senaste nyheterna om utbildning från Guardian"
- "Sök efter artiklar om klimatförändringar"
- "Vilka kategorier finns tillgängliga?"
