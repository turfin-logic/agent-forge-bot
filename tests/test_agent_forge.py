import unittest

from collectors.upgrade_hunter import hunt_practical_upgrades
from engine.blueprint_engine import build_upgrade_blueprints, format_forge_brief
from engine.fleet_auditor import audit_github_fleet


class TestAgentForgeBot(unittest.TestCase):
    def test_fleet_audit_detects_ci_failure_and_missing_license(self):
        def fake_gh(url, token):
            if "/users/demo/repos" in url:
                return [
                    {
                        "full_name": "demo/broken-bot",
                        "name": "broken-bot",
                        "html_url": "https://github.com/demo/broken-bot",
                        "description": "",
                        "license": None,
                        "stargazers_count": 5,
                        "pushed_at": "2026-12-19T00:00:00Z",
                        "open_issues_count": 1,
                        "fork": False,
                        "archived": False,
                        "language": "Python",
                    }
                ]
            if "/actions/runs" in url:
                return {"workflow_runs": [{"conclusion": "failure", "updated_at": "2026-12-19T00:00:00Z"}]}
            return {}

        fleet = audit_github_fleet("demo", fetcher=fake_gh)
        self.assertEqual(len(fleet), 1)
        self.assertEqual(fleet[0]["ci_status"], "failure")
        self.assertLessEqual(fleet[0]["readiness_score"], 50)
        bps = build_upgrade_blueprints(fleet, [])
        self.assertEqual(len(bps), 1)

        md = format_forge_brief("demo", fleet, [], bps)
        self.assertIn("Agent Forge", md)
        self.assertIn("broken-bot", md)

    def test_upgrade_hunter_filters_non_permissive_licenses(self):
        def fake_search(url, token):
            return {
                "items": [
                    {"full_name": "ok/mcp-tool", "html_url": "https://github.com/ok/mcp-tool", "description": "Great MCP", "stargazers_count": 120, "language": "Python", "license": {"spdx_id": "MIT"}},
                    {"full_name": "no/proprietary", "html_url": "https://github.com/no/proprietary", "description": "Closed", "stargazers_count": 900, "language": "Rust", "license": {"spdx_id": "NOASSERTION"}},
                ]
            }

        res = hunt_practical_upgrades(fetcher=fake_search)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["repo"], "ok/mcp-tool")


if __name__ == "__main__":
    unittest.main()
