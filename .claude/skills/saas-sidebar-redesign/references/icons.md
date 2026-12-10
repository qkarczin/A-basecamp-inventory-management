# Inline icon component

This avoids adding a dependency: one small component and a map of simple SVG paths, all on a 24×24 viewBox with `stroke="currentColor"`. If the project already ships an icon library, use that instead.

```vue
<!-- components/AppIcon.vue -->
<template>
  <svg
    viewBox="0 0 24 24" width="20" height="20" fill="none"
    stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"
    aria-hidden="true" focusable="false"
  >
    <path v-for="(d, i) in paths" :key="i" :d="d" />
  </svg>
</template>

<script>
import { computed } from 'vue'

// Each icon is a list of path strings, kept geometric so they read well at 20px.
const ICONS = {
  home: ['M3 11l9-7 9 7', 'M5 10v10h14V10', 'M10 20v-6h4v6'],
  box: ['M3 7l9-4 9 4-9 4-9-4z', 'M3 7v10l9 4 9-4V7', 'M12 11v10'],
  clipboard: ['M9 4h6v3H9z', 'M7 5H5v16h14V5h-2', 'M8 12h8', 'M8 16h5'],
  wallet: ['M3 7h18v13H3z', 'M3 7l3-4h12l1 4', 'M16 13.5h2'],
  'trending-up': ['M3 17l6-6 4 4 8-8', 'M15 7h6v6'],
  truck: ['M2 6h12v10H2z', 'M14 10h4l3 3v3h-7', 'M6 19a2 2 0 100-4 2 2 0 000 4z', 'M17 19a2 2 0 100-4 2 2 0 000 4z'],
  refresh: ['M20 12a8 8 0 11-2.34-5.66', 'M20 4v5h-5'],
  'file-text': ['M6 3h8l4 4v14H6z', 'M14 3v4h4', 'M9 12h6', 'M9 16h6'],
  chart: ['M4 20V10', 'M10 20V4', 'M16 20v-7', 'M3 20h18'],
  users: ['M9 11a4 4 0 100-8 4 4 0 000 8z', 'M2 21v-1a6 6 0 0114 0v1', 'M17 3.5a4 4 0 010 7', 'M22 21v-1a6 6 0 00-4-5.6'],
  settings: ['M12 15a3 3 0 100-6 3 3 0 000 6z', 'M19 12h2M3 12h2M12 3v2M12 19v2M17 7l1.4-1.4M5.6 18.4L7 17M17 17l1.4 1.4M5.6 5.6L7 7'],
  list: ['M8 6h13', 'M8 12h13', 'M8 18h13', 'M3 6h.01', 'M3 12h.01', 'M3 18h.01'],
  'chevrons-left': ['M11 17l-5-5 5-5', 'M18 17l-5-5 5-5'],
  'chevrons-right': ['M13 17l5-5-5-5', 'M6 17l5-5-5-5'],
  globe: ['M12 21a9 9 0 100-18 9 9 0 000 18z', 'M3 12h18', 'M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z'],
}

export default {
  props: { name: { type: String, required: true } },
  setup(props) {
    // Fall back to a dot so a typo is visible in review, not a silent blank.
    const paths = computed(() => ICONS[props.name] ?? ['M12 12h.01'])
    return { paths }
  },
}
</script>
```

Pick icons by meaning, not looks. Common mappings:

| Route | Icon |
|---|---|
| Dashboard / overview | home or chart |
| Inventory / products | box |
| Orders | clipboard |
| Finance / spending | wallet |
| Forecast / analytics | trending-up |
| Restocking / purchasing | truck or refresh |
| Reports | file-text |
| Backlog / tasks | list |
