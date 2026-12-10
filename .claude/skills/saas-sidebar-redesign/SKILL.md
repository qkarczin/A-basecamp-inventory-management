---
name: saas-sidebar-redesign
description: Redesign a Vue 3 application's UI into a modern SaaS-style interface — replace the top navigation bar with a collapsible vertical sidebar on the left (expands to labels, collapses to an icon rail), introduce a shared spacing/color/type token scale, and bring every view to a consistent, polished professional look without changing behavior. Use this skill whenever the user wants to modernize, restyle, "make it look like a SaaS app / admin dashboard", move navigation to a sidebar or side menu, add a left nav, fix inconsistent spacing across pages, or give a Vue (Vite, Vue Router, Composition API or Options API) front end a professional facelift — even if they don't say "sidebar" or "redesign" explicitly.
---

# SaaS sidebar redesign for Vue 3

Goal: the app ends up looking like a well-made SaaS product: a left sidebar for navigation, a calm content area with one spacing rhythm, consistent page headers, cards and tables. **Behavior does not change**: same routes, same data, same filters, same i18n keys. This is a presentation-layer refactor, and the user should be able to diff it and see only template structure and CSS.

Work through the phases in order. Each phase has a reason; if the project makes a step unnecessary, skip it and say so.

## Phase 1 — Discover before touching anything

Read the project's own rules first (CLAUDE.md, CONTRIBUTING, lint config). They win over this skill. Typical things to honor: "delegate .vue edits to agent X", "no emojis in UI", a named color palette, "the repo is public".

Then find:

1. **The shell**: where the current top nav lives. Usually `src/App.vue`, sometimes `src/layouts/*.vue` or a `components/AppHeader.vue`. Note everything in it besides links: brand/logo, language switcher, profile menu, global filter bar, notifications. Those all need a new home.
2. **The routes**: `src/router/*` or `src/main.js`. List every navigable route with its label source (an i18n key like `t('nav.orders')`, or a literal). Labels that are hardcoded today stay hardcoded unless the user asks; flag them in the final report.
3. **The existing visual language**: the colors, font stack, radii and shadows already in use (`grep -ho '#[0-9a-fA-F]\{3,6\}' src | sort | uniq -c | sort -rn | head -30` is a quick census). You are refining this palette, not replacing it. Don't invent a new brand color.
4. **The styling approach**: global CSS in App.vue, scoped styles per view, Tailwind, a UI library (Vuetify, PrimeVue, Element Plus). If a component library owns the layout, use its sidebar/drawer primitives instead of hand-building one, and adapt the rest of this skill to its theming system.
5. **Offsets tied to the old header**: grep components as well as views, e.g. `grep -rn "top: [0-9]\+px\|max-width: 1[0-9]\{3\}px" src`. Sticky filter bars and toolbars often carry `top: 70px` (the old header height) and their own page max-width.
6. **Per-view overrides of shared classes**: `grep -n "^\.page-header\|^\.card\|^\.stat-card\|^\.stats-grid" src/views/*.vue src/components/*.vue`. Scoped rules beat global tokens, so these are the usual reason a page still "looks different" after the redesign.
7. **Anything that depends on current markup**: e2e selectors, tests querying `.nav-tabs a`, etc. (`grep -rn "nav" tests e2e cypress 2>/dev/null`). Keep those hooks or update the tests in the same change.

Before editing, write the user a short plan (5–10 lines): where nav items go, where each utility lands, and which files change.

## Phase 2 — Tokens first

Put design tokens as CSS custom properties on `:root` in the global stylesheet (often the non-scoped `<style>` of App.vue, or `src/assets/main.css`). Everything later refers to these. That is what makes spacing "consistent" instead of "fixed once".

See `references/tokens.md` for the starter set: a 4px spacing scale, type scale, radii, shadows, the semantic color roles, and how to map the project's existing palette onto them.

Rules of thumb:
- Spacing comes only from the scale (`var(--space-4)`). If a value isn't on the scale, round to the nearest step.
- One page gutter, one card padding, one gap between stacked cards. Pick them once and use them everywhere.
- Keep status colors (success/info/warning/danger) exactly as the project defines them, because users have learned what they mean.

## Phase 3 — Build the shell

Replace the top bar with a two-column grid: sidebar and main. The full template, script and CSS are in `references/shell.md`. Adapt them, don't paste them blindly. Key decisions and why:

- **Layout**: `display: grid; grid-template-columns: var(--sidebar-width) 1fr; min-height: 100vh`. Make the sidebar `position: sticky; top: 0; height: 100vh` so it stays put while content scrolls, without the overlap problems of `position: fixed`.
- **No overflow on the sidebar**: leave `.sidebar` at `overflow: visible`. Any `overflow` other than visible clips absolutely-positioned children, including footer dropdowns (language, profile), whichever way they open. Clip long labels on `.nav-item` instead. Only add `overflow-y: auto` if there are so many nav items that the list must scroll, and then render footer menus with `<Teleport to="body">`.
- **Sidebar contents, top to bottom**: brand (logo mark + name), the nav list, then a spacer, then the footer (utilities such as the language switcher and profile, and the collapse toggle). Utilities that need width (a search box, a filter bar) don't belong in a collapsible sidebar. Put them in a slim header at the top of the main column.
- **Global filter bars** stay above page content in the main column, not in the sidebar, because they act on the page.
- **Collapse to an icon rail**: a `collapsed` ref, persisted to `localStorage`, toggles a class on the shell that changes `--sidebar-width` (e.g. 248px ↔ 72px). Labels are hidden with a visually-hidden technique (not `display:none`), so screen readers still announce them. Give each link a `title` so hovering the rail shows the name. The toggle is a real `<button>` with `aria-expanded` and an `aria-label`.
- **Small screens**: below ~900px, default to collapsed so the rail never eats more than 72px. Unless the user asked, don't build a drawer.
- **Active state**: use what Vue Router already provides. `<router-link>` sets `aria-current="page"` and the `router-link-active` / `router-link-exact-active` classes, so style `[aria-current="page"]` and delete hand-rolled `:class="{ active: $route.path === ... }"`. `aria-current` is only set on the exact match, so Home isn't lit on every page; if you also style `.router-link-active` for nested routes, exclude `/`.
- **Icons**: inline SVG, `stroke="currentColor"`, 20px, one consistent stroke width, held in a tiny local map, so no new dependency. Starter paths are in `references/icons.md`. If the project already has an icon library, use it. Never use emojis as icons.
- **Nav items as data**: drive the list from an array (`{ to, labelKey, icon }`) with `v-for` keyed on `to`. That removes duplication and makes the rail/label switch one template.

If the project requires delegating `.vue` work to a specific agent, hand it the plan, the token file contents and the shell reference. Include the reasons above so it keeps the accessibility and active-state details.

## Phase 4 — Sweep the views

Go through every routed view. Start by deleting or reconciling the per-view overrides found in Phase 1 (step 6); otherwise every token change below gets silently cancelled by scoped CSS.

The goal is that all pages share the same skeleton. **If the project already has a page-header convention** (e.g. `.page-header` with `h2` + `p` in every view), keep its class names and restyle them globally instead of renaming. That keeps the template diff near zero. Only introduce the names below when nothing consistent exists:

```
<div class="page">
  <header class="page-header">  title, one-line description, right-aligned actions
  <section class="card"> …       cards stacked with var(--space-6) between them
```

For each view:
- Replace one-off margins/paddings with tokens. Remove `max-width` hacks that fought the old top-nav layout; the main column now owns width (`max-width: var(--content-max)` centered, with page gutters).
- Make page titles use the same element and class everywhere. Inconsistent headings are the most visible sign of an unpolished UI.
- Cards get one border radius, a 1px border (`var(--border)`), and at most `var(--shadow-sm)`. Polished SaaS UIs are flatter than people expect, so prefer border plus subtle shadow over big drop shadows.
- Tables: header row on `var(--surface-muted)`, uppercase 12px labels with letter spacing, row height from the scale, numbers right-aligned with `font-variant-numeric: tabular-nums`, subtle row hover.
- Buttons and inputs: a single height (36px) and radius, with a visible `:focus-visible` ring using `var(--ring)`.
- Leave scripts, computed properties, API calls and i18n keys alone. If you add any UI text, such as a "Collapse sidebar" label, add the key to **every** locale file, not just English.

Keep the diff reviewable: CSS and template wrappers, not rewritten logic. If a view has a real bug unrelated to styling, note it in the report and don't fix it here.

## Phase 5 — Verify in a real browser

The build passing proves almost nothing about a visual redesign. Check it like a user would:

1. `npm run build` (or the project's equivalent) must pass.
2. With the dev server running, open every route in the browser (Playwright MCP if available) at 1440×900 and screenshot it with the sidebar both expanded and collapsed. Also screenshot one page at 390px wide. Save screenshots outside the repo (a temp or scratch directory), or delete them afterwards, so they don't end up in a commit. Tell the user where they are.
3. Look at the screenshots and check:
   - the active item is highlighted on each route, and Home is not highlighted everywhere;
   - the collapsed rail shows icons only, and hovering one shows its name;
   - no horizontal scrollbar at 1440 or 390;
   - wide tables scroll inside their card rather than pushing the page;
   - nothing overlaps the sidebar.
4. If the app has another locale, switch to it once. Longer labels (German, Japanese) are where sidebars overflow.
5. Check the console for new errors. Note pre-existing errors separately; don't claim them as regressions or fix them silently.
6. Confirm the collapse state survives a reload.

Fix what you find, re-screenshot, then report.

## Report

End with a short summary for the user:
- what changed structurally (shell, tokens, views touched)
- the chosen tokens (sidebar widths, gutter, card padding)
- what you verified, and how
- anything you deliberately left alone (hardcoded labels, pre-existing bugs, pages a library owns)

Offer to adjust density or accent color rather than asking a list of questions up front.
