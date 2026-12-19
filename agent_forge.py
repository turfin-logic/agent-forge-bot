#!/usr/bin/env python3
"""
Agent Forge Bot — Open-Source Meta-Architect for Autonomous Bot Fleets.
Audits your GitHub repos for CI failures, silent/stale bots & hygiene gaps,
hunts permissively-licensed MCP servers & zero-cost agent upgrades, and
generates concrete Upgrade Blueprints (Pure Python stdlib, $0 API cost).
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from collectors.upgrade_hunter import hunt_practical_upgrades
from engine.blueprint_engine import build_upgrade_blueprints, format_forge_brief
from engine.fleet_auditor import audit_github_fleet

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VAULT_DIR = os.path.join(BASE_DIR, "vault")
LATEST_MD = os.path.join(VAULT_DIR, "latest_forge_brief.md")
LATEST_JSON = os.path.join(VAULT_DIR, "latest_forge_audit.json")


def run_forge(owner: str = "turfin-logic", max_repos: int = 12) -> dict:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    print(f"[*] Auditing GitHub bot fleet for '{owner}'...")
    fleet = audit_github_fleet(owner=owner, token=token, max_repos=max_repos)
    print(f"    Audited {len(fleet)} non-fork public repos.")

    print("[*] Hunting fresh MIT/Apache MCP servers & practical agent tooling...")
    upgrades = hunt_practical_upgrades(token=token, days_back=21, limit=10)
    print(f"    Discovered {len(upgrades)} permissively-licensed upgrades.")

    blueprints = build_upgrade_blueprints(fleet, upgrades)
    brief_md = format_forge_brief(owner, fleet, upgrades, blueprints)

    os.makedirs(VAULT_DIR, exist_ok=True)
    with open(LATEST_MD, "w", encoding="utf-8") as fh:
        fh.write(brief_md)
    with open(LATEST_JSON, "w", encoding="utf-8") as fh:
        json.dump({"owner": owner, "fleet": fleet, "upgrades": upgrades, "blueprints": blueprints}, fh, indent=2)

    print(f"[+] Wrote Fleet Audit & Upgrade Blueprints -> {LATEST_MD}")
    for bp in blueprints[:5]:
        print(f"    - [{bp['readiness_score']}/100] {bp['target_repo']}: {bp['gap']} ({bp['effort']})")
    return {"fleet": fleet, "upgrades": upgrades, "blueprints": blueprints}


def main() -> None:
    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="Agent Forge Bot CLI")
    parser.add_argument("--audit", action="store_true", help="Run fleet health audit + MCP upgrade hunt")
    parser.add_argument("--owner", type=str, default=os.environ.get("FORGE_OWNER", "turfin-logic"), help="GitHub username/org to audit")
    parser.add_argument("--max-repos", type=int, default=12, help="Max non-fork repos to audit")
    args = parser.parse_args()

    if args.audit:
        run_forge(owner=args.owner, max_repos=args.max_repos)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
