# App shell reference

This is an example shell for `App.vue` using the Composition API. Adapt it to the project:
- Keep the project's existing utilities (language switcher, profile menu, filter bar) and move them into the slots shown here.
- Keep the i18n function the project uses (`t`, `$t`, or literal labels).
- If the project uses the Options API, translate it to that style.

## Template

```vue
<template>
  <div class="app-shell" :class="{ 'is-collapsed': collapsed }">
    <aside class="sidebar" aria-label="Primary">
      <div class="sidebar-brand">
        <span class="brand-mark" aria-hidden="true">{{ brandInitial }}</span>
        <span class="brand-name nav-label">{{ t('nav.companyName') }}</span>
      </div>

      <nav class="sidebar-nav">
        <ul>
          <li v-for="item in navItems" :key="item.to">
            <!-- router-link sets aria-current="page" only on the exact-active link,
                 so "/" is not highlighted on every route when styling [aria-current] -->
            <router-link
              :to="item.to"
              class="nav-item"
              :title="collapsed ? t(item.labelKey) : undefined"
            >
              <AppIcon :name="item.icon" class="nav-icon" />
              <span class="nav-label">{{ t(item.labelKey) }}</span>
            </router-link>
          </li>
        </ul>
      </nav>

      <div class="sidebar-footer">
        <!-- existing utilities go here, e.g. <LanguageSwitcher :compact="collapsed" /> -->
        <button
          type="button"
          class="collapse-toggle"
          :aria-expanded="!collapsed"
          :aria-label="collapsed ? t('nav.expandSidebar') : t('nav.collapseSidebar')"
          @click="collapsed = !collapsed"
        >
          <AppIcon :name="collapsed ? 'chevrons-right' : 'chevrons-left'" />
          <span class="nav-label">{{ t('nav.collapseSidebar') }}</span>
        </button>
      </div>
    </aside>

    <div class="main">
      <!-- optional slim header: page-wide utilities that need width (filters, search, profile) -->
      <header class="main-header">
        <FilterBar />
        <ProfileMenu />
      </header>
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>
```

`router-link` only puts `aria-current="page"` on the **exact** active route. That suits flat navigation. If nested routes like `/orders/123` should keep "Orders" highlighted, also style `.router-link-active`. Exclude the `/` link from that rule, because every path matches `/` as a prefix.

## Script

```js
import { ref, watch, computed } from 'vue'

const STORAGE_KEY = 'sidebar-collapsed'
// Narrow screens start collapsed so the rail never eats more than 72px of a phone.
// After that, the user's explicit choice is remembered.
const stored = localStorage.getItem(STORAGE_KEY)
const collapsed = ref(stored !== null ? stored === 'true' : window.matchMedia('(max-width: 900px)').matches)
watch(collapsed, v => localStorage.setItem(STORAGE_KEY, String(v)))

const navItems = [
  { to: '/', labelKey: 'nav.overview', icon: 'home' },
  { to: '/inventory', labelKey: 'nav.inventory', icon: 'box' },
  // ...one entry per route, in the order the old top nav used
]
```

If the project uses `<script setup>`, write it that way. Otherwise return these from `setup()`.

## CSS (global, non-scoped)

```css
.app-shell {
  display: grid;
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr); /* minmax(0,…) lets wide tables shrink instead of overflowing */
  min-height: 100vh;
  background: var(--bg);
  transition: grid-template-columns var(--duration) var(--ease);
}
.app-shell.is-collapsed { --sidebar-width: var(--sidebar-width-collapsed); }

.sidebar {
  position: sticky; top: 0; height: 100vh;
  display: flex; flex-direction: column;
  gap: var(--space-2);
  padding: var(--space-4) var(--space-3);
  background: var(--sidebar-bg);
  border-right: 1px solid var(--border);
  /* overflow stays visible: any other value clips the footer dropdowns */
}

.sidebar-brand {
  display: flex; align-items: center; gap: var(--space-3);
  height: 40px; padding: 0 var(--space-2); margin-bottom: var(--space-4);
}
.brand-mark {
  flex: none; width: 32px; height: 32px; border-radius: var(--radius-md);
  display: grid; place-items: center;
  background: var(--text); color: var(--surface); font-weight: 600;
}
.brand-name { font-weight: 600; color: var(--sidebar-text-active); }

.sidebar-nav ul { list-style: none; margin: 0; padding: 0; display: grid; gap: var(--space-1); }

.nav-item, .collapse-toggle {
  display: flex; align-items: center; gap: var(--space-3);
  height: 36px; padding: 0 var(--space-3);
  border-radius: var(--radius-md);
  color: var(--sidebar-text); text-decoration: none;
  font-size: var(--text-base); font-weight: 500;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; /* clip long labels here, not on .sidebar */
  transition: background var(--duration) var(--ease), color var(--duration) var(--ease);
}
.nav-item:hover, .collapse-toggle:hover { background: var(--sidebar-item-hover); color: var(--sidebar-text-active); }
.nav-item[aria-current="page"] { background: var(--sidebar-item-active); color: var(--sidebar-text-active); }
.nav-item[aria-current="page"] .nav-icon { color: var(--accent); }
.nav-item:focus-visible, .collapse-toggle:focus-visible { outline: none; box-shadow: 0 0 0 3px var(--ring); }

.nav-icon { flex: none; width: 20px; height: 20px; }

.sidebar-footer { margin-top: auto; display: grid; gap: var(--space-2); padding-top: var(--space-4); border-top: 1px solid var(--border); }
.collapse-toggle { width: 100%; border: 0; background: none; cursor: pointer; font: inherit; }

/* Collapsed rail: hide labels visually and keep them for assistive tech. */
.is-collapsed .nav-label {
  position: absolute; width: 1px; height: 1px; overflow: hidden;
  clip: rect(0 0 0 0); clip-path: inset(50%); white-space: nowrap;
}
.is-collapsed .nav-item,
.is-collapsed .collapse-toggle,
.is-collapsed .sidebar-brand { justify-content: center; padding: 0; }

.main { display: flex; flex-direction: column; min-width: 0; }
.main-header {
  position: sticky; top: 0; z-index: 10;
  display: flex; align-items: center; justify-content: space-between; gap: var(--space-4);
  min-height: 56px; padding: var(--space-3) var(--page-gutter);
  /* align with .content: same gutter so header items line up with page titles */
  background: color-mix(in srgb, var(--bg) 85%, transparent);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--border);
}
.content {
  width: 100%; max-width: var(--content-max); margin: 0 auto;
  padding: var(--space-8) var(--page-gutter) var(--space-12);
}

/* Shared page skeleton, used by every view */
.page { display: grid; gap: var(--stack-gap); }
.page-header { display: flex; align-items: flex-end; justify-content: space-between; gap: var(--space-4); flex-wrap: wrap; }
.page-title { margin: 0; font-size: var(--text-2xl); line-height: var(--leading-tight); font-weight: 600; color: var(--text); letter-spacing: -0.01em; }
.page-description { margin: var(--space-1) 0 0; color: var(--text-muted); font-size: var(--text-base); }

.card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-lg); box-shadow: var(--shadow-sm); padding: var(--card-padding); }
.card-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: var(--space-4); }
.card-title { margin: 0; font-size: var(--text-lg); font-weight: 600; }

.table-wrap { overflow-x: auto; margin: 0 calc(-1 * var(--card-padding)); }
.table-wrap table { width: 100%; border-collapse: collapse; font-size: var(--text-base); }
.table-wrap th {
  text-align: left; padding: var(--space-3) var(--space-4);
  background: var(--surface-muted); color: var(--text-muted);
  font-size: var(--text-xs); font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em;
  border-bottom: 1px solid var(--border);
}
.table-wrap td { padding: var(--space-3) var(--space-4); border-bottom: 1px solid var(--border); }
.table-wrap tr:hover td { background: var(--surface-muted); }
.num { text-align: right; font-variant-numeric: tabular-nums; }
```

## Common pitfalls

- **Nested scroll**: if `body` or `#app` has `height: 100vh; overflow: hidden` left over from the old layout, the sticky sidebar breaks. Remove it.
- **Leftover top-nav offsets**: old views often have `margin-top` or `padding-top` to clear a fixed header. Delete them.
- **Grid blowout**: without `minmax(0, 1fr)` and `min-width: 0` on `.main`, a wide table makes the whole page scroll sideways.
- **Transitions**: animating `grid-template-columns` is smooth in current browsers. Animating `width` on the sidebar and `margin-left` on the main column is the older, janky way.
- **Dropdowns in the footer**: a language or profile menu opened from the bottom of the sidebar must open **upward**, and to the right of the rail when collapsed (`left: calc(100% + 8px); bottom: 0`). That only works while `.sidebar` keeps `overflow: visible`.
- **Existing header components**: filter bars and toolbars that were positioned under the old header are usually separate components with `position: sticky; top: <header height>` and their own max-width. Set `top: 0` and switch to `var(--content-max)` there too.
- **Script style**: match each file's existing style. If App.vue uses `export default { setup() }` and components use `<script setup>`, keep that split rather than converting files.
