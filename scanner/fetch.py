"""Downloads Claude desktop app, Claude Code CLI and Agent SDK releases. Nothing downloaded is ever executed."""

import base64
import hashlib
import json
import re
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

CACHE = Path.home() / "Library/Caches/ClaudeCodeTracker"
DESKTOP_URL = "https://api.anthropic.com/api/desktop/darwin/universal/dmg/latest/redirect"
CLI_URL = "https://downloads.claude.ai/claude-code-releases"
REGISTRY = "https://registry.npmjs.org"
PACKAGES = {"cli": "@anthropic-ai/claude-code", "sdk": "@anthropic-ai/claude-agent-sdk", "native": "@anthropic-ai/claude-code-darwin-arm64"}
ASARS = ("app.asar", "ion-dist.asar")
VERSION = re.compile(r"\d+(?:\.\d+)+")


def curl(*arguments):
  return subprocess.run(["curl", "-fsS", *arguments], check=True, capture_output=True, text=True).stdout


def download(url, target, quiet=False):
  if not quiet:
    print(f"downloading {url}")

  subprocess.run(["curl", "-fsSL" if quiet else "-fL", *([] if quiet else ["--progress-bar"]), "-o", str(target), url], check=True)


def checked(archive, dist):
  algorithm, expected = dist["integrity"].split("-", 1)

  if base64.b64encode(hashlib.new(algorithm, archive.read_bytes()).digest()).decode() != expected:
    raise SystemExit(f"{archive.name} failed its integrity check")


def replace_versions(kind, version, fill):
  """Fills a fresh folder for `version` and drops the cached folders of other versions."""
  root = CACHE / kind
  folder = root / version

  if folder.exists():
    return folder

  root.mkdir(parents=True, exist_ok=True)
  staging = Path(tempfile.mkdtemp(dir=root, prefix=".staging-"))

  try:
    fill(staging)
  except BaseException:
    shutil.rmtree(staging)
    raise

  for old in root.iterdir():
    if old != staging:
      shutil.rmtree(old)

  staging.rename(folder)
  return folder


def releases(package):
  """[(version, release date, npm entry)] of an npm package's stable versions, oldest first."""
  document = json.loads(curl(f"{REGISTRY}/{PACKAGES[package]}"))
  found = [(version, document["time"][version][:10], entry) for version, entry in document["versions"].items() if VERSION.fullmatch(version)]
  return sorted(found, key=lambda release: tuple(map(int, release[0].split("."))))


def desktop_release():
  location = curl("-o", "/dev/null", "-w", "%{redirect_url}", DESKTOP_URL).strip()
  found = re.fullmatch(r"https://downloads\.claude\.ai/releases/darwin/universal/(\d+(?:\.\d+)+)/Claude-[0-9a-f]+\.dmg", location)

  if not found:
    raise SystemExit(f"unexpected desktop redirect: {location!r}")

  return found.group(1), location


def desktop(version, location):
  """Returns the folder holding this desktop release's asar archives."""
  def fill(staging):
    image = staging / "Claude.dmg"
    mount = Path(tempfile.mkdtemp(prefix="claude-dmg-"))
    download(location, image)
    subprocess.run(["hdiutil", "attach", "-nobrowse", "-readonly", "-noautoopen", "-mountpoint", str(mount), str(image)], check=True, capture_output=True)

    try:
      resources = mount / "Claude.app/Contents/Resources"

      for name in ASARS:
        shutil.copyfile(resources / name, staging / name)
    finally:
      subprocess.run(["hdiutil", "detach", str(mount)], check=True, capture_output=True)
      mount.rmdir()

    image.unlink()

  return replace_versions("desktop", version, fill)


def cli_release():
  version = curl(f"{CLI_URL}/latest").strip()

  if not VERSION.fullmatch(version):
    raise SystemExit(f"unexpected CLI version: {version!r}")

  return version


def cli(version):
  """Returns this CLI release's darwin-arm64 binary, which stays non-executable."""
  def fill(staging):
    entry = json.loads(curl(f"{CLI_URL}/{version}/manifest.json"))["platforms"]["darwin-arm64"]
    binary = staging / "claude"
    download(f"{CLI_URL}/{version}/darwin-arm64/claude", binary)
    binary.chmod(0o444)
    digest = hashlib.sha256()

    with binary.open("rb") as stream:
      for block in iter(lambda: stream.read(1 << 20), b""):
        digest.update(block)

    if digest.hexdigest() != entry["checksum"] or binary.stat().st_size != entry["size"]:
      raise SystemExit(f"CLI {version} failed its checksum or size check")

  return replace_versions("cli", version, fill) / "claude"


def unpack_sdk(entry, staging):
  """Writes the SDK's bundled JS and every top-level type definition file into `staging`; early releases keep their types in sdkTypes.d.ts."""
  archive = staging / "sdk.tgz"
  download(entry["dist"]["tarball"], archive, quiet=True)
  checked(archive, entry["dist"])

  with tarfile.open(archive) as bundle:
    for member in bundle.getmembers():
      name = member.name.removeprefix("package/")

      if "/" not in name and (name == "sdk.mjs" or name.endswith(".d.ts")):
        (staging / name).write_bytes(bundle.extractfile(member).read())

  archive.unlink()


def sdk(version, entry):
  """Returns the folder holding this Agent SDK release's type definitions and bundled JS."""
  return replace_versions("sdk", version, lambda staging: unpack_sdk(entry, staging))


def npm_cli(entry, staging):
  """Writes a CLI release from npm into `staging`: its bundled JS, or the darwin-arm64 binary once releases went native."""
  if "claude-code-darwin-arm64" not in json.dumps(entry.get("optionalDependencies", {})):
    archive = staging / "cli.tgz"
    download(entry["dist"]["tarball"], archive, quiet=True)
    checked(archive, entry["dist"])

    with tarfile.open(archive) as bundle:
      (staging / "cli.js").write_bytes(bundle.extractfile(f"package/{entry['bin']['claude']}").read())

    archive.unlink()
    return staging / "cli.js"

  native = json.loads(curl(f"{REGISTRY}/{PACKAGES['native']}/{entry['version']}"))
  archive = staging / "native.tgz"
  download(native["dist"]["tarball"], archive, quiet=True)
  checked(archive, native["dist"])

  with tarfile.open(archive) as bundle:
    (staging / "claude").write_bytes(bundle.extractfile("package/claude").read())

  archive.unlink()
  return staging / "claude"
