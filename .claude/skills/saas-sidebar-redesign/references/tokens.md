# Design tokens

Put these on `:root` in the global (non-scoped) stylesheet. Map the **semantic** names to the project's existing colors. The hex values below are a neutral slate default to use only when the project has no palette of its own.

```css
:root {
  /* Spacing: 4px base. Use only these. */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;
  --space-10: 40px;
  --space-12: 48px;

  /* Layout */
  --sidebar-width-expanded: 248px;
  --sidebar-width-collapsed: 72px;
  --sidebar-width: var(--sidebar-width-expanded);
  --content-max: 1280px;
  --page-gutter: var(--space-8);      /* drops to --space-4 on small screens */
  --card-padding: var(--space-6);
  --stack-gap: var(--space-6);        /* between stacked cards/sections */

  /* Type */
  --font-sans: "Inter", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  --text-xs: 12px;
  --text-sm: 13px;
  --text-base: 14px;   /* SaaS UIs read best at 14px body */
  --text-lg: 16px;
  --text-xl: 20px;
  --text-2xl: 24px;    /* page titles */
  --leading-tight: 1.25;
  --leading-normal: 1.5;

  /* Shape */
  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --shadow-sm: 0 1px 2px rgb(15 23 42 / 0.05);
  --shadow-md: 0 4px 12px rgb(15 23 42 / 0.08);

  /* Color roles: map to the project's palette */
  --bg: #f8fafc;               /* app background behind cards */
  --surface: #ffffff;          /* cards, sidebar */
  --surface-muted: #f1f5f9;    /* table headers, hover */
  --border: #e2e8f0;
  --text: #0f172a;
  --text-muted: #64748b;
  --text-subtle: #94a3b8;
  --accent: #2563eb;           /* use the project's existing primary */
  --accent-soft: #eff6ff;      /* active nav background */
  --ring: rgb(37 99 235 / 0.35);

  /* Sidebar: light by default. For a dark sidebar, override only these. */
  --sidebar-bg: var(--surface);
  --sidebar-text: var(--text-muted);
  --sidebar-text-active: var(--text);
  --sidebar-item-hover: var(--surface-muted);
  --sidebar-item-active: var(--accent-soft);

  /* Motion */
  --ease: cubic-bezier(0.2, 0, 0, 1);
  --duration: 180ms;
}

@media (max-width: 900px) {
  :root { --page-gutter: var(--space-4); }
}

@media (prefers-reduced-motion: reduce) {
  :root { --duration: 0ms; }
}
```

## Mapping an existing palette

1. Run the hex census from Phase 1. The most frequent dark color is usually `--text`. The most frequent light gray is usually `--border`. The most frequent saturated color is usually `--accent`.
2. Keep status colors (green/blue/yellow/red badges) as they are. Don't route them through `--accent`.
3. If the old top bar was dark (e.g. `#0f172a`), the user may like a dark sidebar. Set `--sidebar-bg: #0f172a; --sidebar-text: #94a3b8; --sidebar-text-active: #fff; --sidebar-item-hover: rgb(255 255 255 / 0.06); --sidebar-item-active: rgb(255 255 255 / 0.1);` and check the contrast. Otherwise default to light.
4. Don't add a web font download unless the project already loads one; the system stack is fine.

## Using the tokens

- After the tokens exist, replace hardcoded colors in views with the role variables wherever the role is obvious. Leave chart series colors alone.
- If a spacing value isn't on the scale, round it: 15px becomes `--space-4`, 30px becomes `--space-8`, 10px becomes `--space-3`.
