"""Per-product version timelines: the releases scanned and, for each item, the ranges of releases that had it.

A range is [first version with the item, last version with it], the last left null while the newest release still has it.
"""

import json

PRODUCTS = ("cli", "desktop", "sdk")


def key(version):
  return tuple(map(int, version.split(".")))


def empty(complete):
  """`complete` says whether the timeline starts at the product's first release, so its first version is when items were added."""
  return {"complete": complete, "versions": [], "items": {}}


def read(path):
  return json.loads(path.read_text(encoding="utf-8"))


def write(path, timeline):
  timeline["items"] = dict(sorted(timeline["items"].items()))
  path.write_text(json.dumps(timeline, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def latest(timeline):
  return timeline["versions"][-1]["version"] if timeline["versions"] else None


def record(timeline, version, released, present):
  """Appends a release newer than every recorded one and updates each item's ranges."""
  previous = latest(timeline)

  if previous and key(version) <= key(previous):
    raise ValueError(f"{version} is not newer than {previous}")

  timeline["versions"].append({"version": version, "released": released})

  for item, ranges in timeline["items"].items():
    if ranges[-1][1] is None and item not in present:
      ranges[-1][1] = previous

  for item in present:
    ranges = timeline["items"].setdefault(item, [])

    if not ranges or ranges[-1][1] is not None:
      ranges.append([version, None])
