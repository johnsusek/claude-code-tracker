"""The registry of every item name the tracker knows, with what a scan cannot tell on its own.

Each entry may carry `direction` (a control request's sender: toCLI or toHost) and `artifact` (a name the scan finds
that is not a product item, such as a prompt tag of an internal side query, kept so discovery does not add it again).
"""

import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "data/registry.json"


def read():
  return json.loads(PATH.read_text(encoding="utf-8"))


def write(registry):
  PATH.write_text(json.dumps(dict(sorted(registry.items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def add(registry, items, directions=None):
  for item in items:
    registry.setdefault(item, {})

  for name, direction in (directions or {}).items():
    registry.setdefault(f"control:{name}", {})["direction"] = direction
