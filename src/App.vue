<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from "vue";
import ChangesView from "./ChangesView.vue";
import { currentItems, latest, products, repository, sections } from "./data";
import FilterTabs from "./FilterTabs.vue";
import { format, strings } from "./strings";
import TrackerSection from "./TrackerSection.vue";

let hash = ref(window.location.hash.slice(1));
let route = computed(() => hash.value.split("/"));
let page = computed(() => (route.value[0] === "changes" ? "changes" : "tracker"));
let query = ref("");
let product = ref("");
let grouped = ref(true);
let searched = computed(() => currentItems.filter((item) => item.name.toLowerCase().includes(query.value.trim().toLowerCase())));
let matches = computed(() => searched.value.filter((item) => !product.value || item.sources.includes(product.value as never)));
let tabs = computed(() => [
  { value: "", label: strings.tracker.all, count: searched.value.length },
  ...products.map((value) => ({ value, label: strings.products[value], count: searched.value.filter((item) => item.sources.includes(value)).length })),
]);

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
        <label class="toggle"><input v-model="grouped" type="checkbox" />{{ strings.tracker.grouped }}</label>
        <FilterTabs v-model="product" :label="strings.tracker.product" :tabs="tabs" />
      </div>
      <p v-if="!matches.length" class="panel empty">{{ strings.tracker.noMatches }}</p>
      <template v-if="grouped">
        <TrackerSection v-for="section in sections" :key="section" :section="section" :items="matches.filter((item) => item.section === section)" />
      </template>
      <TrackerSection v-else :items="matches" />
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
