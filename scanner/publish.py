"""Builds the public items.json and releases.json from the timelines and the registry."""

from scanner import catalog, timeline


def released(history):
  return {entry["version"]: entry["released"] for entry in history["versions"]}


def items(histories, known):
  """One entry per item any timeline has, except scan artifacts."""
  dates = {product: released(history) for product, history in histories.items()}
  following = {
    product: dict(zip([entry["version"] for entry in history["versions"]], [entry["version"] for entry in history["versions"][1:]]))
    for product, history in histories.items()
  }
  names = sorted({item for history in histories.values() for item in history["items"]})
  found = []

  for item in names:
    if known.get(item, {}).get("artifact"):
      continue

    prefix, name = item.split(":", 1)
    direction = known.get(item, {}).get("direction")
    category, group = catalog.category(item, direction)
    entry = {
      "id": item, "kind": prefix, "name": name, "category": category, "group": group, "section": catalog.section(item),
      **({"direction": direction} if direction else {}), "sources": [], "added": {}, "removed": {}, "ranges": {},
    }

    for product, history in histories.items():
      ranges = history["items"].get(item)

      if not ranges:
        continue

      first = ranges[0][0]
      exact = history["complete"] or first != history["versions"][0]["version"]
      entry["added"][product] = {"version": first, "released": dates[product][first], "exact": exact}
      entry["ranges"][product] = ranges
      end = ranges[-1][1]

      if end is None:
        entry["sources"].append(product)
      else:
        gone = following[product][end]
        entry["removed"][product] = {"version": gone, "released": dates[product][gone]}

    found.append(entry)

  return found


def releases(histories, known):
  """Per product, newest first: each release with the items it added and removed against the one before it."""
  found = {}

  for product, history in histories.items():
    versions = [entry["version"] for entry in history["versions"]]
    previous = dict(zip(versions[1:], versions))
    added = {version: [] for version in versions}
    removed = {version: [] for version in versions}

    for item, ranges in history["items"].items():
      if known.get(item, {}).get("artifact"):
        continue

      for start, end in ranges:
        added[start].append(item)

        if end is not None:
          removed[versions[versions.index(end) + 1]].append(item)

    found[product] = [
      {
        **entry, "previous": previous.get(entry["version"]),
        "baseline": not history["complete"] and entry["version"] == versions[0],
        "added": sorted(added[entry["version"]]), "removed": sorted(removed[entry["version"]]),
      }
      for entry in reversed(history["versions"])
    ]

  return found
