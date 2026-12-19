"""
Practical Upgrade Blueprint & Actionable Bot Idea Generator.
Translates audited fleet gaps + newly hunted MCP/CLI tools into concrete,
buildable engineering upgrades (zero generic filler).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, List


def build_upgrade_blueprints(fleet: List[Dict], upgrades: List[Dict]) -> List[Dict]:
    blueprints: List[Dict] = []
    for r in fleet:
        if not r.get("gaps"):
            continue
        top_gap = r["gaps"][0]
        if "FAILED" in top_gap:
            action = "Inspect failed GitHub Actions log, add an offline regression test, and push fix."
            effort = "15 min"
        elif "No GitHub Actions" in top_gap:
            action = "Add a lightweight `.github/workflows/ci.yml` running unit tests on push + PR."
            effort = "10 min"
        elif "LICENSE" in top_gap:
            action = "Add standard MIT `LICENSE` and clear Quick Start in `README.md` so others can safely fork/use it."
            effort = "5 min"
        elif "Dormant" in top_gap:
            action = "Either attach a weekly patrol cron or archive cleanly to keep your public profile sharp."
            effort = "5 min"
        else:
            action = "Add a crisp 1-line problem/outcome description + live demo link in repo settings."
            effort = "5 min"

        blueprints.append(
            {
                "target_repo": r["repo"],
                "readiness_score": r["readiness_score"],
                "gap": top_gap,
                "action": action,
                "effort": effort,
            }
        )
    return blueprints[:6]


def format_forge_brief(owner: str, fleet: List[Dict], upgrades: List[Dict], blueprints: List[Dict]) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    avg_score = round(sum(r["readiness_score"] for r in fleet) / len(fleet), 1) if fleet else 0
    lines = [
        f"# 🛠️ Agent Forge — Fleet Health & Practical Upgrade Blueprint (`{owner}`)",
        "",
        f"- **Generated:** {now}",
        f"- **Public Repos Audited:** `{len(fleet)}` | **Average Readiness Score:** `{avg_score}/100`",
        f"- **Fresh Permissive MCP/Agent Upgrades Found:** `{len(upgrades)}`",
        "",
        "## 1. Fleet Health Scorecard",
        "| Repo | Language | CI Status | License | Readiness | Top Gap |",
        "|---|---|---|---|---|---|",
    ]
    for r in fleet:
        gap_txt = r["gaps"][0] if r["gaps"] else "✅ Clean"
        lines.append(
            f"| [{r['name']}]({r['url']}) | `{r['language']}` | `{r['ci_status']}` | `{r['license']}` | `{r['readiness_score']}/100` | {gap_txt} |"
        )

    lines.extend(["", "## 2. Highest-ROI Quick Upgrades (Do These First)"])
    if blueprints:
        for i, bp in enumerate(blueprints, 1):
            lines.append(f"{i}. **`{bp['target_repo']}`** (`{bp['effort']}`) — *Gap:* {bp['gap']} → **Fix:** {bp['action']}")
    else:
        lines.append("- ✅ All audited public repos are healthy and green!")

    lines.extend(["", "## 3. Practical Open-Source MCP & Agent Building Blocks (MIT/Apache Only)"])
    for i, u in enumerate(upgrades[:8], 1):
        lines.append(
            f"{i}. **[{u['repo']}]({u['url']})** (`{u['stars']:,}⭐` · `{u['language']}` · `{u['license']}` · `{u['kind']}`) — {u['description'] or 'Open repo for architecture.'}"
        )

    lines.append("")
    return "\n".join(lines)
