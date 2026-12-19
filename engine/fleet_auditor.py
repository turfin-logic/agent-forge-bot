"""
Autonomous Bot Fleet Health & Silence Auditor.
Checks a GitHub owner's public repositories for:
- Failing or missing CI/CD workflow runs
- Silent/stale automation (green cron runs with 0 recent dispatches/activity)
- Missing README / LICENSE / description hygiene
Computes an honest 0-100 Readiness Score per repo (100% pure Python stdlib).
"""

from __future__ import annotations

import json
import urllib.request
from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional


USER_AGENT = "AgentForgeBot/1.0 (+https://github.com/turfin-logic/agent-forge-bot)"

# Manually managed / production-frozen repos that Agent Forge must never flag or touch
DEFAULT_IGNORE_REPOS = frozenset({
    "cuberun",
    "turfin-logic/cuberun",
})


def _gh_get(url: str, token: str = "", timeout: int = 15):
    headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _days_ago(iso_str: str) -> int:
    if not iso_str:
        return 999
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return max(0, int((datetime.now(timezone.utc) - dt).total_seconds() // 86400))
    except Exception:
        return 999


def audit_github_fleet(
    owner: str,
    token: str = "",
    max_repos: int = 12,
    ignore_repos: Optional[set] = None,
    fetcher: Optional[Callable[[str, str], object]] = None,
) -> List[Dict]:
    """Audits an owner's non-fork repositories and flags concrete practical upgrade gaps."""
    get_fn = fetcher or _gh_get
    ignored = {x.strip().lower() for x in (ignore_repos or set())} | set(DEFAULT_IGNORE_REPOS)
    try:
        repos = get_fn(f"https://api.github.com/users/{owner}/repos?sort=pushed&per_page=30", token)
    except Exception as exc:
        print(f"[WARN] Fleet list failed gracefully: {exc}")
        return []

    audited: List[Dict] = []
    for r in (repos or []):
        if r.get("fork") or r.get("archived"):
            continue
        r_name = str(r.get("name") or "").strip().lower()
        r_full = str(r.get("full_name") or "").strip().lower()
        if r_name in ignored or r_full in ignored:
            continue
        if len(audited) >= max_repos:
            break

        full_name = str(r.get("full_name") or "")
        name = str(r.get("name") or "")
        desc = str(r.get("description") or "").strip()
        lic = (r.get("license") or {}).get("spdx_id") or "NONE"
        stars = int(r.get("stargazers_count") or 0)
        pushed_days = _days_ago(str(r.get("pushed_at") or ""))
        open_issues = int(r.get("open_issues_count") or 0)

        # Check latest Actions run status
        ci_status = "none"
        ci_age_days = 999
        try:
            runs_data = get_fn(f"https://api.github.com/repos/{full_name}/actions/runs?per_page=1", token)
            runs = (runs_data or {}).get("workflow_runs") or []
            if runs:
                ci_status = str(runs[0].get("conclusion") or runs[0].get("status") or "unknown")
                ci_age_days = _days_ago(str(runs[0].get("updated_at") or ""))
        except Exception:
            ci_status = "unknown"

        gaps: List[str] = []
        score = 100

        if not desc:
            gaps.append("Missing repo description (hurts GitHub discovery)")
            score -= 10
        if lic == "NONE":
            gaps.append("Missing open-source LICENSE (add MIT)")
            score -= 10
        if ci_status == "failure":
            gaps.append("Latest GitHub Actions run FAILED — inspect logs & fix")
            score -= 30
        elif ci_status == "none":
            gaps.append("No GitHub Actions CI/automation workflow detected")
            score -= 15
        if pushed_days > 45 and ci_age_days > 30:
            gaps.append(f"Dormant ({pushed_days}d since last push) — archive or schedule patrol")
            score -= 15

        audited.append(
            {
                "repo": full_name,
                "name": name,
                "url": str(r.get("html_url") or ""),
                "language": str(r.get("language") or "Mixed"),
                "stars": stars,
                "license": lic,
                "open_issues": open_issues,
                "pushed_days_ago": pushed_days,
                "ci_status": ci_status,
                "readiness_score": max(10, score),
                "gaps": gaps,
            }
        )

    audited.sort(key=lambda x: (x["readiness_score"], -x["stars"]))
    return audited
