import { format, strings } from "./strings";

export type Product = "cli" | "desktop" | "sdk";

export interface Added {
  version: string;
  released: string;
  exact: boolean;
}

export interface Item {
  id: string;
  kind: string;
  name: string;
  category: string;
  group: string;
  section: string;
  direction?: "toCLI" | "toHost";
  sources: Product[];
  added: Partial<Record<Product, Added>>;
  removed: Partial<Record<Product, { version: string; released: string }>>;
}

export interface Release {
  version: string;
  released: string;
  previous: string | null;
  baseline: boolean;
  added: string[];
  removed: string[];
}

interface Version {
  version: string;
  released: string;
}

export let products: Product[] = ["cli", "desktop", "sdk"];
export let repository = "https://github.com/johnsusek/claude-code-tracker";
export let latest: Record<Product, Version>;
export let sections: string[] = [];
export let items: Item[] = [];
export let currentItems: Item[] = [];
export let itemsById = new Map<string, Item>();
export let releases: Record<Product, Release[]>;

export async function load() {
  let [itemsFile, releasesFile] = await Promise.all(["./items.json", "./releases.json"].map(async (url) => (await fetch(url)).json()));
  latest = itemsFile.latest;
  sections = itemsFile.sections;
  items = itemsFile.items;
  currentItems = items.filter((item) => item.sources.length);
  itemsById = new Map(items.map((item) => [item.id, item]));
  releases = releasesFile.releases;
}

/** The source that had the item first, by release date. */
export function firstAdded(item: Item) {
  let found = products.flatMap((product) => {
    let added = item.added[product];
    return added ? [{ product, ...added }] : [];
  });
  return found.sort((left, right) => left.released.localeCompare(right.released))[0];
}

export function formatDate(value: string) {
  return new Intl.DateTimeFormat("en-US", { dateStyle: "medium", timeZone: "UTC" }).format(new Date(value));
}

export function addedLabel(item: Item) {
  let first = firstAdded(item);
  let version = `${strings.products[first.product]} ${first.version}`;
  return first.exact ? version : format(strings.tracker.addedBefore, { version });
}
