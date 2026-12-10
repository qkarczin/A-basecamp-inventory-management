<template>
  <svg
    class="app-icon"
    viewBox="0 0 24 24"
    width="20"
    height="20"
    fill="none"
    stroke="currentColor"
    stroke-width="1.75"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    focusable="false"
  >
    <path v-for="(d, i) in paths" :key="i" :d="d" />
  </svg>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  name: { type: String, required: true }
})

// Inline stroke icons (24x24 grid), no icon dependency. Colour comes from currentColor.
const ICONS = {
  home: ['M3 11l9-8 9 8', 'M5 10v10h14V10', 'M10 20v-6h4v6'],
  box: ['M21 8l-9-5-9 5 9 5 9-5z', 'M3 8v8l9 5 9-5V8', 'M12 13v8'],
  clipboard: [
    'M9 4h6v3H9z',
    'M15 5h3a1 1 0 011 1v14a1 1 0 01-1 1H6a1 1 0 01-1-1V6a1 1 0 011-1h3',
    'M9 12h6',
    'M9 16h6'
  ],
  wallet: [
    'M3 7a2 2 0 012-2h13v4',
    'M3 7v11a2 2 0 002 2h15a1 1 0 001-1V9a1 1 0 00-1-1H5a2 2 0 01-2-1z',
    'M16 14h2'
  ],
  'trending-up': ['M3 17l6-6 4 4 8-8', 'M15 7h6v6'],
  truck: [
    'M2 6h12v11H2z',
    'M14 10h4l4 4v3h-8',
    'M7 20a2 2 0 100-4 2 2 0 000 4z',
    'M17 20a2 2 0 100-4 2 2 0 000 4z'
  ],
  'file-text': [
    'M14 3H6a1 1 0 00-1 1v16a1 1 0 001 1h12a1 1 0 001-1V8l-5-5z',
    'M14 3v5h5',
    'M9 13h6',
    'M9 17h6'
  ],
  'chevrons-left': ['M11 17l-5-5 5-5', 'M18 17l-5-5 5-5'],
  'chevrons-right': ['M13 17l5-5-5-5', 'M6 17l5-5-5-5']
}

const paths = computed(() => ICONS[props.name] || [])
</script>

<style scoped>
.app-icon {
  flex-shrink: 0;
}
</style>
