<script setup lang="ts">
import { computed } from "vue";
import { formatDate, itemsById, products, releases, type Product } from "./data";
import { go } from "./route";
import SortHeading from "./SortHeading.vue";
import { format, strings } from "./strings";
import { useTable } from "./useTable";

let props = defineProps<{ product: string; version: string }>();
let product = computed(() => (products.includes(props.product as Product) ? (props.product as Product) : "cli"));
let release = computed(() => releases[product.value].find((entry) => entry.version === props.version) ?? releases[product.value][0]);
let changes = computed(() => [
  ...release.value.added.map((id) => ({ change: strings.changes.added, kind: "added", id })),
  ...release.value.removed.map((id) => ({ change: strings.changes.removed, kind: "removed", id })),
]);
let table = useTable(changes, {
  change: (entry) => entry.change,
  item: (entry) => itemsById.get(entry.id)?.name ?? entry.id,
  category: (entry) => itemsById.get(entry.id)?.category ?? "",
});

function choose(nextProduct: string, nextVersion = "") {
  go(`changes/${nextProduct}${nextVersion ? `/${nextVersion}` : ""}`);
}
</script>

<template>
  <section class="view" aria-labelledby="changes-heading">
    <h1 id="changes-heading" class="section-title">{{ strings.changes.title }}</h1>
    <div class="panel">
      <div class="panel-heading">
        <div>
          <h2>{{ strings.products[product] }} {{ release.version }}</h2>
          <p class="subtle">
            <time :datetime="release.released">{{ format(strings.changes.released, { date: formatDate(release.released) }) }}</time>
          </p>
        </div>
        <div class="pickers">
          <label>
            <span>{{ strings.changes.product }}</span>
            <select :value="product" @change="choose(($event.target as HTMLSelectElement).value)">
              <option v-for="entry in products" :key="entry" :value="entry">{{ strings.products[entry] }}</option>
            </select>
          </label>
          <label>
            <span>{{ strings.changes.version }}</span>
            <select :value="release.version" @change="choose(product, ($event.target as HTMLSelectElement).value)">
              <option v-for="entry in releases[product]" :key="entry.version" :value="entry.version">{{ entry.version }} ({{ entry.added.length + entry.removed.length }})</option>
            </select>
          </label>
        </div>
      </div>
      <div class="panel-body">
        <p v-if="release.baseline" class="subtle">{{ strings.changes.baseline }}</p>
        <p v-else-if="release.previous" class="subtle">{{ format(strings.changes.comparedWith, { version: release.previous }) }}</p>
        <p v-else class="subtle">{{ strings.changes.first }}</p>
        <template v-if="!release.baseline">
          <p v-if="!changes.length" class="subtle">{{ strings.changes.none }}</p>
          <div v-else class="table-scroll changes-table">
            <p class="result-count">{{ changes.length === 1 ? strings.changes.countOne : format(strings.changes.count, { count: changes.length }) }}</p>
            <table>
              <thead>
                <tr>
                  <SortHeading :direction="table.directionFor('change')" @sort="table.sortBy('change')">{{ strings.changes.columns.change }}</SortHeading>
                  <SortHeading :direction="table.directionFor('item')" @sort="table.sortBy('item')">{{ strings.changes.columns.item }}</SortHeading>
                  <SortHeading :direction="table.directionFor('category')" @sort="table.sortBy('category')">{{ strings.changes.columns.category }}</SortHeading>
                </tr>
              </thead>
              <tbody>
                <tr v-for="entry in table.rows.value" :key="`${entry.kind}/${entry.id}`" :class="`change-${entry.kind}`">
                  <td>{{ entry.change }}</td>
                  <th scope="row">
                    <code>{{ itemsById.get(entry.id)?.name ?? entry.id }}</code>
                  </th>
                  <td>{{ itemsById.get(entry.id)?.category }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </template>
      </div>
    </div>
  </section>
</template>
