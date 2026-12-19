# 🛠️ Agent Forge Bot (Open Source)

**A Self-Auditing Meta-Architect for Autonomous GitHub Bot Fleets & AI Agent Builders.**

Pure Python stdlib · Zero paid APIs · MIT License.

## What It Does Automatically
1. **Fleet Health & Silence Auditor (`engine/fleet_auditor.py`)**: Scans your GitHub repos for failing CI workflows, dormant/silent bots, missing CI, missing open-source licenses, and computes an honest `0–100` Readiness Score.
2. **Permissive MCP & Agent Upgrade Hunter (`collectors/upgrade_hunter.py`)**: Continuously hunts fast-rising **MIT / Apache-2.0** MCP servers and practical Python/Rust/TS agent building blocks.
3. **Actionable Upgrade Blueprints (`engine/blueprint_engine.py`)**: Turns every detected fleet gap into a 5–15 minute engineering fix and dispatches a crisp GitHub Issue twice a week.

## Quick Start
```bash
python agent_forge.py --audit --owner your-github-username
```

## License
MIT
