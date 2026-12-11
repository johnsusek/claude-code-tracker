<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/icon-dark.svg">
    <img src="assets/icon-light.svg" width="96" height="96" alt="">
  </picture>
</p>

<h1 align="center">Claude Code Tracker</h1>

A list of every tool, control request, transcript record, hook event and XML tag in the Claude Code CLI, desktop app and Agent SDK, with the version that added each one. It is not affiliated with Anthropic.

Browse it at [johnsusek.github.io/claude-code-tracker](https://johnsusek.github.io/claude-code-tracker/).

## Features

- The Tracker page groups items by feature and shows the version that added each one and the products that ship it. Search by name or filter by product.
- The Changes page lists what each CLI, desktop app or SDK release added and removed.
- [`items.json`](https://johnsusek.github.io/claude-code-tracker/items.json) and [`releases.json`](https://johnsusek.github.io/claude-code-tracker/releases.json) hold the same data for other projects, described by the JSON Schemas in [`schema/`](schema/).
- A GitHub workflow scans new releases every day and republishes the site.

CLI and Agent SDK versions go back to their first npm releases. Desktop app history starts at 18.19841.1, so items that release already had show "18.19841.1 or earlier".

## Use the data

Item ids are `kind:name`, such as `control:can_use_tool` or `tag:system-reminder`, and stay stable. To list what CLI 2.1.340 added:

```sh
curl -s https://johnsusek.github.io/claude-code-tracker/releases.json | jq '.releases.cli[] | select(.version == "2.1.340") | .added'
```

## Requirements

- Python 3.9 or later
- Node 22.12 or later
- macOS to scan, since the desktop app ships as a disk image

## Build

```sh
npm ci
npm run build
npm run preview
```

The build writes the site and the JSON files to `dist/`.

## Scan

```sh
scripts/scan
```

This records each product whose newest release is not yet in `data/history/`. Add `--local` to also put the item names found in your transcripts under `~/.claude/projects` into `data/registry.json`. Only the names are saved.

`scripts/backfill` rebuilds the CLI and SDK history from every npm release. It downloads about 40 GB and caches what it found per release.

## Tests

```sh
python3 -B -m unittest discover -s tests -t .
```

How the scan finds items is in [ARCHITECTURE.md](ARCHITECTURE.md).

## License

MIT
