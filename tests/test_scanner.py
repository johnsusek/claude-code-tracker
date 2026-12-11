import unittest

from scanner import catalog, collect, publish, timeline


def history(complete, *releases):
  found = timeline.empty(complete)

  for version, released, present in releases:
    timeline.record(found, version, released, set(present))

  return found


class TimelineTests(unittest.TestCase):
  def test_ranges_close_on_the_last_release_with_the_item(self):
    found = history(True, ("1.0.0", "2026-01-01", ["tool:Read", "tool:Gone"]), ("1.0.1", "2026-01-02", ["tool:Read"]), ("1.1.0", "2026-01-03", ["tool:Read", "tool:Gone"]))
    self.assertEqual(found["items"], {"tool:Read": [["1.0.0", None]], "tool:Gone": [["1.0.0", "1.0.0"], ["1.1.0", None]]})

  def test_older_release_is_refused(self):
    found = history(True, ("1.0.10", "2026-01-01", []))

    with self.assertRaises(ValueError):
      timeline.record(found, "1.0.9", "2026-01-02", set())


class PublishTests(unittest.TestCase):
  def setUp(self):
    self.histories = {
      "cli": history(True, ("2.0.0", "2026-01-01", ["control:interrupt"]), ("2.0.1", "2026-01-05", ["control:interrupt", "tool:Read"]), ("2.0.2", "2026-01-09", ["tool:Read"])),
      "desktop": history(False, ("18.1.0", "2026-01-03", ["tool:Read", "tag:noise"])),
      "sdk": history(True),
    }
    self.known = {"control:interrupt": {"direction": "toCLI"}, "tag:noise": {"artifact": True}}

  def test_items_carry_added_and_removed_versions(self):
    found = {item["id"]: item for item in publish.items(self.histories, self.known)}
    self.assertNotIn("tag:noise", found)
    self.assertEqual(found["tool:Read"]["added"], {
      "cli": {"version": "2.0.1", "released": "2026-01-05", "exact": True},
      "desktop": {"version": "18.1.0", "released": "2026-01-03", "exact": False},
    })
    self.assertEqual(found["tool:Read"]["sources"], ["cli", "desktop"])
    self.assertEqual(found["control:interrupt"]["sources"], [])
    self.assertEqual(found["control:interrupt"]["removed"], {"cli": {"version": "2.0.2", "released": "2026-01-09"}})
    self.assertEqual(found["control:interrupt"]["direction"], "toCLI")
    self.assertEqual(found["control:interrupt"]["group"], "Control requests: host to CLI")

  def test_releases_list_changes_newest_first(self):
    found = publish.releases(self.histories, self.known)
    self.assertEqual([(entry["version"], entry["added"], entry["removed"]) for entry in found["cli"]], [
      ("2.0.2", [], ["control:interrupt"]), ("2.0.1", ["tool:Read"], []), ("2.0.0", ["control:interrupt"], []),
    ])
    self.assertTrue(found["desktop"][0]["baseline"])
    self.assertFalse(found["cli"][-1]["baseline"])


class CollectTests(unittest.TestCase):
  def test_cli_presence_ignores_longer_names(self):
    registry = {"control:interrupt": {}, "tag:fork-boilerplate": {}}
    self.assertEqual(collect.cli_items("interrupt_all\nfork-boilerplate", registry, discover=False), {"tag:fork-boilerplate"})

  def test_local_names_skip_unknown_servers_and_fields(self):
    seen = {"record:summary": 3, "field:secret": 1, "tool:mcp__mine__run": 2, "tool:mcp__ccd_sidebar__open": 1, "tool:Read": 9}
    self.assertEqual(collect.local_items(seen, {}, {"ccd_sidebar"}), {"record:summary", "tool:mcp__ccd_sidebar__open", "tool:Read"})


class CatalogTests(unittest.TestCase):
  def test_groups_related_items(self):
    self.assertEqual(catalog.group("tag", "artifact-view-context"), "Artifacts")
    self.assertEqual(catalog.group("tag", "summary"), "Other XML tags")
    self.assertEqual(catalog.group("tool", "mcp__computer-use__screenshot"), "Computer Use")
    self.assertEqual(catalog.group("tool", "mcp__Claude_Code_iOS_Simulator__simulator"), "Claude Code iOS Simulator")
    self.assertEqual(catalog.category("tool:mcp__claude-in-chrome__navigate"), ("Integrations", "Claude in Chrome"))
    self.assertEqual(catalog.category("tool:Bash"), ("Built-in tools", "Built-in tools"))

  def test_first_matching_section_wins(self):
    self.assertEqual(catalog.section("tool:Bash"), "Tool calls")
    self.assertEqual(catalog.section("field:gitBranch"), "Git and worktrees")
    self.assertEqual(catalog.section("tool:NoSuchTool"), "Unsorted")


if __name__ == "__main__":
  unittest.main()
