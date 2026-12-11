"""Finds the registry's items, and new ones, in each product's text."""

import re
from collections import defaultdict

from scanner import extract

# Categories whose known names count as found when the CLI's string pool still spells them.
PRESENCE = ("tag", "record", "attachment", "system", "origin", "origin-key", "turn-origin", "denial", "field", "control", "task-status", "init")
# Categories whose new names the CLI's pool lists beside known ones; the rest are too short and common to tell from other words.
LISTED = ("control", "system")
# Values local transcripts carry on their own; fields and tags only count when already known.
LOCAL = ("record", "attachment", "system", "origin", "origin-key", "turn-origin", "denial")


def named(registry):
  names = defaultdict(set)

  for item in registry:
    prefix, name = item.split(":", 1)
    names[prefix].add(name)

  return names


def strict(text, source):
  """For a CLI that shipped as JS: whether a name without `_` or `-` is a whole literal, a property, or a tag, since prose spells plain words too."""
  words = set(text.split("\n")) | set(re.findall(r"[.{,]([\w$]+)(?![\w$])", source)) | set(re.findall(r"</?([\w-]+)[>\s/]", source))

  def present(name):
    return extract.spells(text, name) if re.search(r"[_-]", name) else name in words

  return present


def cli_items(text, registry, discover=True, source=None):
  """Known items the CLI's pool spells, plus new tags and listed names when `discover` is set.

  `source` is the bundled JS of a CLI from before the compiled releases; `text` is then its string literals.
  """
  names = named(registry)
  present = strict(text, source) if source else lambda name: extract.spells(text, name)
  found = {f"{prefix}:{name}" for prefix in PRESENCE for name in names[prefix] if present(name)}
  found |= {f"tool:{name}" for name in names["tool"] if not name.startswith("mcp__") and present(name)}

  if not discover:
    return found

  everything = {name for group in names.values() for name in group}
  found |= set(extract.cli_tags(text, set()))

  for prefix in LISTED:
    found |= extract.between(text, prefix, names[prefix], everything)

  return found


def desktop_items(text, registry):
  """Items the desktop app's JS has, and the MCP servers it hosts; its hosted tools count once the registry knows them."""
  names = named(registry)
  hosted = extract.desktop_tools(text)
  found = set(extract.tags(text, names["tag"])) | set(extract.initialize_fields(text))
  found |= {item for item in hosted if item[5:] in names["tool"]}
  return found, {item.split("__")[1] for item in hosted}


def local_items(seen, registry, servers):
  """Names local transcripts carry that belong in the registry: product values, known fields and tags, and tools of built-in or desktop-hosted servers."""
  names = named(registry)
  found = set()

  for item in seen:
    prefix, name = item.split(":", 1)
    tool = prefix == "tool" and (not name.startswith("mcp__") or name.split("__")[1] in servers)

    if name != "None" and (prefix in LOCAL or (prefix in ("field", "tag") and name in names[prefix]) or tool):
      found.add(item)

  return found
