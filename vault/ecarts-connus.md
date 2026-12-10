---
tags: [basecamp-inventory]
---
# Écarts connus

Relevés par lecture du code le 2026-12-10, non reproduits dans le navigateur. Voir [[architecture]].

- `api.js` appelle `/api/tasks`, absent de `main.py`.
- `Dashboard.vue` utilise `PurchaseOrderModal`, composant inexistant ; aucune route `/api/purchase-orders`.
- Le serveur renvoie `has_purchase_order`, le Dashboard teste `purchase_order_id`.
- `Reports.vue` contourne `api.js`, ignore les filtres et la traduction.
- `Spending.vue` n'applique que la période, et pas aux graphiques.
- Certains KPI du Dashboard sont codés en dur.
- `Backlog.vue` n'a pas de route.
- `total_backlog_items` ignore les filtres.
- Le README annonce les filtres sur tous les endpoints, à tort.
- `Orders.vue` (All Orders) formate le total avec `toLocaleString()` sans locale : le format suit la langue du navigateur (ex. « $30 259,27 ») et ignore la langue de l'app.
- Dashboard : warning `Failed to resolve component: PurchaseOrderModal` (composant absent).
