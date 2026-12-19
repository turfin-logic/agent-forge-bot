"""
Practical Zero-Cost Upgrade & MCP / Automation Tool Hunter.
Hunts real, permissively-licensed MCP servers, CLI automations, and lightweight
AI agent building blocks that can immediately upgrade existing bots.
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Callable, Dict, List, Optional


USER_AGENT = "AgentForgeBot/1.0 (+https://github.com/turfin-logic/agent-forge-bot)"
PERMISSIVE = {"MIT", "APACHE-2.0", "BSD-2-CLAUSE", "BSD-3-CLAUSE", "ISC", "MPL-2.0"}


def _gh_get(url: str, token: str = "", timeout: int = 15) -> Dict:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def hunt_practical_upgrades(
    token: str = "",
    days_back: int = 21,
    limit: int = 10,
    fetcher: Optional[Callable[[str, str], Dict]] = None,
) -> List[Dict]:
    """Finds fast-rising, permissively-licensed MCP servers & zero-cost agent tools."""
    since = (datetime.now(timezone.utc) - timedelta(days=days_back)).strftime("%Y-%m-%d")
    queries = [
        ("MCP_SERVER", f"(topic:mcp-server OR \"model context protocol\") created:>={since} stars:>=20"),
        ("AGENT_TOOLING", f"(topic:ai-agents OR topic:automation OR topic:cli) (python OR rust OR typescript) created:>={since} stars:>=40"),
    ]
    get_fn = fetcher or _gh_get
    seen = set()
    found: List[Dict] = []

    for kind, q in queries:
        encoded = urllib.parse.urlencode({"q": q, "sort": "stars", "order": "desc", "per_page": 8})
        url = f"https://api.github.com/search/repositories?{encoded}"
        try:
            data = get_fn(url, token)
        except Exception as exc:
            print(f"[WARN] Upgrade hunt ({kind}) failed gracefully: {exc}")
            continue

        for r in data.get("items") or []:
            full_name = str(r.get("full_name") or "").strip()
            if not full_name or full_name.lower() in seen:
                continue
            lic = str((r.get("license") or {}).get("spdx_id") or "UNSPECIFIED").upper()
            if lic not in PERMISSIVE:
                continue
            seen.add(full_name.lower())
            found.append(
                {
                    "id": f"upg:{full_name.lower()}",
                    "kind": kind,
                    "repo": full_name,
                    "url": str(r.get("html_url") or ""),
                    "description": str(r.get("description") or "").strip()[:220],
                    "stars": int(r.get("stargazers_count") or 0),
                    "language": str(r.get("language") or ""),
                    "license": lic,
                }
            )

    found.sort(key=lambda x: x.get("stars", 0), reverse=True)
    return found[:limit]
