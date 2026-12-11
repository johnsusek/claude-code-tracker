<script setup lang="ts">
import { computed } from "vue";
import { addedLabel, firstAdded, formatDate, type Item } from "./data";
import SortHeading from "./SortHeading.vue";
import { strings } from "./strings";
import { useTable } from "./useTable";

/** `grouping` names the column every row shares because the page is grouped by it, which the table leaves out. */
let props = defineProps<{ section?: string; items: Item[]; grouping?: string; collapsed?: boolean }>();
let emit = defineEmits<{ toggle: [] }>();
let slug = props.section?.toLowerCase().replace(/[^a-z0-9]+/g, "-") ?? "all";
let rows = computed(() => props.items);
let table = useTable(rows, {
  name: (item) => item.name,
  category: (item) => item.category,
  added: (item) => firstAdded(item)?.released ?? "",
  sources: (item) => sourceText(item),
});

function sourceText(item: Item) {
  return item.sources.map((product) => strings.products[product]).join(", ");
}

function categoryHelp(category: string) {
  let [head, ...rest] = category.split(/[^A-Za-z0-9]+/);
  let key = head.toLowerCase() + rest.map((word) => word[0].toUpperCase() + word.slice(1).toLowerCase()).join("");
  return (strings.categoryHelp as Record<string, string>)[key];
}
</script>

<template>
  <section
    v-if="items.length"
    class="view"
    :id="`tracker/${slug}`"
    :aria-labelledby="section ? `${slug}-heading` : undefined"
    :aria-label="section ? undefined : strings.tracker.title"
  >
    <h2 v-if="section" :id="`${slug}-heading`" class="section-title">
      <button class="disclosure" type="button" :aria-expanded="!collapsed" :aria-controls="`${slug}-table`" @click="emit('toggle')">{{ section }}</button>
    </h2>
    <div v-show="!collapsed" :id="`${slug}-table`" class="panel table-scroll">
      <table class="inventory-table">
        <thead>
          <tr>
            <SortHeading :direction="table.directionFor('name')" @sort="table.sortBy('name')">{{ strings.tracker.columns.item }}</SortHeading>
            <SortHeading v-if="grouping !== 'category'" :direction="table.directionFor('category')" @sort="table.sortBy('category')">{{
              strings.tracker.columns.category
            }}</SortHeading>
            <SortHeading v-if="grouping !== 'version'" :direction="table.directionFor('added')" @sort="table.sortBy('added')">{{ strings.tracker.columns.added }}</SortHeading>
            <SortHeading :direction="table.directionFor('sources')" @sort="table.sortBy('sources')">{{ strings.tracker.columns.sources }}</SortHeading>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in table.rows.value" :key="item.id">
            <th scope="row">
              <code>{{ item.name }}</code>
            </th>
            <td v-if="grouping !== 'category'" :title="categoryHelp(item.category)">{{ item.category }}</td>
            <td v-if="grouping !== 'version'">
              <time :datetime="firstAdded(item).released" :title="formatDate(firstAdded(item).released)">{{ addedLabel(item) }}</time>
            </td>
            <td>{{ sourceText(item) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
