<script setup lang="ts">
defineProps<{ label: string; tabs: { value: string; label: string; count: number }[] }>();
let selected = defineModel<string>({ required: true });
</script>

<template>
  <div class="filter-tabs" role="group" :aria-label="label">
    <button v-for="tab in tabs" :key="tab.value" class="filter-tab" type="button" :aria-pressed="selected === tab.value" @click="selected = tab.value">
      {{ tab.label }}<strong class="tab-count">{{ tab.count }}</strong>
    </button>
  </div>
</template>
