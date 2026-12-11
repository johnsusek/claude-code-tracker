import { computed, ref } from "vue";

/** The hash holds the page path and, after `?`, the view's search, filters and sort, so every view has a link. */
let hash = ref(window.location.hash.slice(1));

window.addEventListener("hashchange", () => (hash.value = window.location.hash.slice(1)));

export let path = computed(() => hash.value.split("?")[0]);
let params = computed(() => new URLSearchParams(hash.value.split("?")[1] ?? ""));

/** Navigates to another path and keeps the current parameters. */
export function go(nextPath: string) {
  let search = params.value.toString();
  window.location.hash = search ? `${nextPath}?${search}` : nextPath;
}

/** A parameter as a writable ref; the fallback and values outside `allowed` stay out of the URL. */
export function param<Value extends string>(name: string, fallback: Value, allowed?: readonly Value[]) {
  return computed<Value>({
    get: () => {
      let value = params.value.get(name) as Value | null;
      return value && (!allowed || allowed.includes(value)) ? value : fallback;
    },
    set: (value) => {
      let next = new URLSearchParams(params.value);

      if (value === fallback) next.delete(name);
      else next.set(name, value);

      let search = next.toString();
      hash.value = search ? `${path.value}?${search}` : path.value;
      history.replaceState(null, "", `#${hash.value}`);
    },
  });
}
