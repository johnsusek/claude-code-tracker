<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, reactive, ref, watch } from "vue";
import ChangesView from "./ChangesView.vue";
import { addedLabel, currentItems, firstAdded, latest, products, repository, sections, type Item } from "./data";
import FilterTabs from "./FilterTabs.vue";
import { format, strings } from "./strings";
import TrackerSection from "./TrackerSection.vue";

let hash = ref(window.location.hash.slice(1));
let route = computed(() => hash.value.split("/"));
let page = computed(() => (route.value[0] === "changes" ? "changes" : "tracker"));
let query = ref("");
let product = ref("");
let groupBy = ref<"none" | "feature" | "category" | "version">("feature");
let groupings = { feature: (item: Item) => item.section, category: (item: Item) => item.category, version: addedLabel };
let groups = computed(() => {
  let mode = groupBy.value;

  if (mode === "none") return [];

  let found = new Map<string, Item[]>();

  for (let item of matches.value) {
    let title = groupings[mode](item);
    found.set(title, [...(found.get(title) ?? []), item]);
  }

  let entries = [...found].map(([title, items]) => ({ key: `${mode}/${title}`, title, items }));

  if (mode === "feature") return sections.flatMap((section) => entries.filter((entry) => entry.title === section));

  if (mode === "category") return entries.sort((left, right) => left.title.localeCompare(right.title));

  return entries.sort(
    (left, right) => firstAdded(right.items[0]).released.localeCompare(firstAdded(left.items[0]).released) || right.title.localeCompare(left.title, undefined, { numeric: true }),
  );
});
let collapsed = reactive(new Set<string>());
let allCollapsed = computed(() => groups.value.every((group) => collapsed.has(group.key)));
let searched = computed(() => currentItems.filter((item) => item.name.toLowerCase().includes(query.value.trim().toLowerCase())));
let matches = computed(() => searched.value.filter((item) => !product.value || item.sources.includes(product.value as never)));
let tabs = computed(() => [
  { value: "", label: strings.tracker.all, count: searched.value.length },
  ...products.map((value) => ({ value, label: strings.products[value], count: searched.value.filter((item) => item.sources.includes(value)).length })),
]);

function toggle(key: string) {
  if (!collapsed.delete(key)) collapsed.add(key);
}

function toggleAll() {
  if (allCollapsed.value) return collapsed.clear();

  for (let group of groups.value) collapsed.add(group.key);
}

function focusContent() {
  document.getElementById("content")?.focus();
}

function syncHash() {
  hash.value = window.location.hash.slice(1);
}

onMounted(() => window.addEventListener("hashchange", syncHash));
onUnmounted(() => window.removeEventListener("hashchange", syncHash));

watch(
  hash,
  async (id) => {
    await nextTick();
    document.getElementById(id)?.scrollIntoView();
  },
  { immediate: true },
);
</script>

<template>
  <a class="skip-link" href="#content" @click.prevent="focusContent">{{ strings.site.skip }}</a>
  <header class="masthead">
    <div class="frame masthead-inner">
      <a href="#tracker" class="brand">{{ strings.site.name }}</a>
      <nav class="navigation" :aria-label="strings.site.navigation">
        <a href="#tracker" :aria-current="page === 'tracker' ? 'page' : undefined">{{ strings.nav.tracker }}</a>
        <a href="#changes" :aria-current="page === 'changes' ? 'page' : undefined">{{ strings.nav.changes }}</a>
      </nav>
      <a class="repo-link" :href="repository">{{ strings.site.github }}</a>
    </div>
  </header>

  <main id="content" class="frame" tabindex="-1">
    <ChangesView v-if="page === 'changes'" :product="route[1] ?? ''" :version="route[2] ?? ''" />
    <template v-else>
      <h1 class="visually-hidden">{{ strings.tracker.title }}</h1>
      <div class="filters">
        <label class="search-field">{{ strings.tracker.search }}<input v-model="query" type="search" /></label>
        <label class="group-by">
          <span>{{ strings.tracker.groupBy }}</span>
          <select v-model="groupBy">
            <option v-for="(label, value) in strings.tracker.groupings" :key="value" :value="value">{{ label }}</option>
          </select>
        </label>
        <button v-if="groups.length" class="filter-tab" type="button" @click="toggleAll">{{ allCollapsed ? strings.tracker.expandAll : strings.tracker.collapseAll }}</button>
        <FilterTabs v-model="product" :label="strings.tracker.product" :tabs="tabs" />
      </div>
      <p v-if="!matches.length" class="panel empty">{{ strings.tracker.noMatches }}</p>
      <TrackerSection v-if="groupBy === 'none'" :items="matches" />
      <TrackerSection
        v-for="group in groups"
        v-else
        :key="group.key"
        :section="group.title"
        :items="group.items"
        :grouping="groupBy"
        :collapsed="collapsed.has(group.key)"
        @toggle="toggle(group.key)"
      />
    </template>

    <footer class="site-footer">
      <p>{{ format(strings.footer.latest, { cli: latest.cli.version, desktop: latest.desktop.version, sdk: latest.sdk.version }) }}</p>
      <nav class="download-links" :aria-label="strings.footer.downloads">
        <a href="./items.json">{{ strings.footer.items }}</a>
        <a href="./releases.json">{{ strings.footer.releases }}</a>
        <a :href="`${repository}/tree/main/schema`">{{ strings.footer.schema }}</a>
      </nav>
    </footer>
  </main>
</template>
