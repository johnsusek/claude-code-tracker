# Architecture

## Data

- `data/registry.json` lists every item name the tracker knows. An entry may have `direction` (which side sends a control request) or `artifact`. An artifact is a name the scan finds that isn't a product item, such as the prompt tag of an internal side query; the registry holds on to it so discovery won't add it again, and the site leaves it out.
- `data/history/cli.json`, `desktop.json` and `sdk.json` are timelines. Each holds the releases scanned, oldest first, with release dates, and for each item the ranges of releases that had it: `[first version, last version]`, the last null while the newest release still has it. `complete` says whether the timeline starts at the product's first release.
- `scripts/data generate` writes `items.json` and `releases.json` in `.generated/` from the timelines and the registry. The site imports them, and `scripts/data package` copies them and `schema/` into `dist/`.

## Scanning

`scanner/fetch.py` downloads releases and never runs them. The desktop app comes from the macOS disk image, the newest CLI from `downloads.claude.ai`, older CLIs and every SDK release from npm. Each download is checked against its published checksum.

`scanner/bundles.py` reads each product as text:

- Desktop app: the JS and JSON files in its `app.asar` and `ion-dist.asar` archives, outside `node_modules`.
- CLI since 2.1.113: the string runs of the `__BUN` segment of the compiled darwin-arm64 binary. The image has no JS source, so literals sit in a pool, often run together.
- CLI before 2.1.113: the string literals of the bundled `cli.js`, one per line, so both eras are read the same way.
- SDK: `sdk.d.ts`, `sdk-tools.d.ts` and `sdk.mjs`.

`scanner/collect.py` finds items in that text:

- CLI: a registry name is present when the pool spells it other than as the start of a longer `_` or `-` name. In a JS release, a plain name with no `_` or `-` also has to be a whole literal, a property name or a tag, because prose in the bundled JS spells common words like `Monitor`. New XML tags are names the pool both opens and closes; new control requests and system subtypes are names listed between two known ones.
- Desktop app: tags from code shapes that only parse or write tags (regex alternations, closing-tag literals, templates around an interpolated value), keys of the initialize request, and MCP tools the app hosts, counted once the registry knows them.
- SDK: message types, system subtypes and control requests from the type unions, hook events from `HOOK_EVENTS`, tools from `sdk-tools.d.ts`, and the direction of each control request from the bundled JS.
- Local transcripts (`scripts/scan --local`): record types, attachment types, system subtypes, origins and denial kinds; built-in tools and tools of servers the desktop app hosts; fields and tags only when already known. Only the names are saved.

## Backfill

`scripts/backfill` scans every stable npm release of the CLI and SDK in parallel, checking only registry names (no discovery), and rebuilds both timelines from scratch. Results are cached per release and per registry under `~/Library/Caches/ClaudeCodeTracker/backfill`, so a rerun after the registry gains names downloads everything again, and a rerun without changes downloads nothing.

## Limits

- In compiled releases the CLI check is a substring check, so a common name can count as present before the feature existed if the CLI spelled it in unrelated text. A plain name the strict JS check missed can show 2.1.113, the first compiled release, as the version that added it.
- New record types, attachment types and similar values reach the registry only through `--local` scans or the SDK's types.
- A name added to the registry after the backfill gets CLI and SDK versions from the next daily scan on, until the backfill runs again.
- Desktop app releases are only available from the newest installer, so desktop history starts at the first scan.

## Sections and categories

`scanner/catalog.py` names each kind's category, groups MCP tools by server and XML tags by prefix, and assigns feature sections by glob patterns, the first match winning. Items no pattern matches land in Unsorted until a pattern is added.
