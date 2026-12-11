import { computed, type ComputedRef } from "vue";
import { param } from "./route";

export type SortDirection = "ascending" | "descending";

let collator = new Intl.Collator(undefined, {
  numeric: true,
  sensitivity: "base",
});

export function useTable<Row, Column extends string>(items: ComputedRef<Row[]>, columns: Record<Column, (row: Row) => string>) {
  let sortParam = param<string>("sort", "");
  let sort = computed(() => {
    let column = sortParam.value.replace(/^-/, "") as Column;

    if (!(column in columns)) return undefined;

    return { column, direction: (sortParam.value.startsWith("-") ? "descending" : "ascending") as SortDirection };
  });
  let rows = computed(() => {
    let order = sort.value;
    if (!order) return items.value;

    let value = columns[order.column];
    let direction = order.direction === "ascending" ? 1 : -1;
    return [...items.value].sort((left, right) => direction * collator.compare(value(left), value(right)));
  });

  /** Ascending, then descending (written `-column`), then unsorted. */
  function sortBy(column: Column) {
    if (sort.value?.column !== column) sortParam.value = column;
    else if (sort.value.direction === "ascending") sortParam.value = `-${column}`;
    else sortParam.value = "";
  }

  function directionFor(column: Column) {
    return sort.value?.column === column ? sort.value.direction : undefined;
  }

  return { sortBy, directionFor, rows };
}
