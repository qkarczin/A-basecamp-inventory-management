---
tags: [basecamp-inventory]
source: server/main.py, client/src
---
# Architecture

- **Client** : `App.vue` (barre latérale de navigation, `FilterBar` globale), vues routées Dashboard, Inventory, Orders, Demand, Spending, Restocking, Reports. `api.js` (axios) appelle directement `http://localhost:8001/api`, sans proxy Vite.
- **État partagé** : composables `useFilters` (refs au niveau module, donc singleton), `useI18n` (en/ja), `useAuth` (factice).
- **API** : `server/main.py`, filtrage par `apply_filters` et `filter_by_month`, modèles Pydantic.
- **Données** : `server/mock_data.py` charge `server/data/*.json` une fois au démarrage.

## Flux d'un filtre

`FilterBar` → refs de `useFilters` → `watch` de la vue → `getCurrentFilters()` (période → `month`, lieu → `warehouse`) → `api.js` → FastAPI → refs → `computed`.

Tous les filtres ne s'appliquent pas à toutes les vues : voir [[ecarts-connus]].

## Réassort (Restocking)

- Vue `/restocking` : un curseur de budget, et une recommandation calculée côté client à partir des prévisions de demande (`unit_cost`, `lead_time_days` ajoutés à `demand_forecasts.json`).
- Algorithme glouton : tri par tendance (hausse, stable, baisse) puis par croissance ; on prend chaque article en entier tant qu'il tient, et le dernier article est servi partiellement.
- `POST /api/restocking-orders` : le serveur recalcule les prix (le client n'est pas cru), refuse un total supérieur au budget (400), et fixe le délai à celui de l'article le plus lent. La livraison prévue est la date de soumission plus ce délai.
- Stockage en mémoire (liste `restocking_orders`), perdu au redémarrage. `GET /api/restocking-orders` alimente la section « Submitted Orders » de l'onglet Orders.
- Décisions validées par l'utilisateur le 2026-12-10.

## Design UI (refonte « control room »)

- La barre du haut est remplacée par une barre latérale à gauche, rétractable en rail d'icônes (248px / 72px). L'état est mémorisé dans `localStorage` (`sidebarCollapsed`) ; elle est rétractée par défaut sous 900px.
- Barre latérale graphite `#0f172a`, avec un accent ambre `#f59e0b` réservé à l'élément actif. L'ambre reste hors du contenu, car le jaune y signifie déjà « warning » dans les badges.
- Les jetons de design sont des variables CSS sur `:root` dans `App.vue` (espacements de 4px, typo, rayons, couleurs). La police IBM Plex Sans est auto-hébergée via `@fontsource/ibm-plex-sans`, et les icônes sont des SVG inline (`AppIcon.vue`).
- Les cartes sont plates, avec une bordure et sans ombre ; les en-têtes de tableau sont en casse normale ; les chiffres utilisent `tabular-nums`. La sidebar n'a aucun `overflow`, sinon les menus déroulants du pied (langue, profil) seraient coupés.
- Les surcharges scopées de `.card`, `.page-header` et `.stat-card` ont été supprimées dans Inventory, Reports et Dashboard. Restent volontairement : les libellés en majuscules du Dashboard (`.section-title`, KPI).
- Décisions validées par l'utilisateur le 2026-12-10. Le skill réutilisable est dans `.claude/skills/saas-sidebar-redesign/`.

## Rapports (Reports)

- `GET /api/reports/quarterly` et `/monthly-trends` acceptent les 4 filtres et passent par `apply_filters` + `filter_by_month`, comme `/api/orders` : les totaux concordent.
- Le trimestre est calculé depuis la date (toutes années), trié par (année, trimestre) ; montants arrondis au centime côté serveur ; modèles `QuarterlyReport` et `MonthlyTrend`.
- `Reports.vue` (Composition API) passe par `api.js`, recharge à chaque changement de filtre, traduit tout (`reports.*`) et formate via `formatCurrencyWithDecimals` (USD/JPY). Plus de « YTD » : la page affiche la période couverte.
- Corrigé le 2026-12-10 (bug bounty).

## Tests

64 tests backend (dont `test_restocking.py` et `test_reports.py`) : `cd tests && uv run --project ../server pytest`. Pas de tests frontend.
