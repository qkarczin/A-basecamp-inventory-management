<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
      <p class="filters-note">{{ t('restocking.filtersNote') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card budget-card">
        <div class="budget-row">
          <label for="budget-slider" class="budget-label">{{ t('restocking.budget') }}</label>
          <span class="budget-value">{{ formatMoney(budget) }}</span>
        </div>
        <input
          id="budget-slider"
          v-model.number="budget"
          class="budget-slider"
          type="range"
          min="0"
          :max="maxBudget"
          step="100"
        />
        <div class="budget-scale">
          <span>{{ formatMoney(0) }}</span>
          <span>{{ formatMoney(maxBudget) }}</span>
        </div>
      </div>

      <div class="stats-grid">
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.summary.totalCost') }}</div>
          <div class="stat-value">{{ formatMoney(totalCost, 2) }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.summary.remainingBudget') }}</div>
          <div class="stat-value">{{ formatMoney(remainingBudget, 2) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.summary.itemsCount') }}</div>
          <div class="stat-value">{{ recommendations.length }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('restocking.summary.longestLeadTime') }}</div>
          <div class="stat-value">{{ t('restocking.days', { count: longestLeadTime }) }}</div>
        </div>
      </div>

      <div v-if="submittedOrder" class="success-message">
        {{ t('restocking.success', { orderNumber: submittedOrder.order_number }) }}
        <router-link to="/orders">{{ t('restocking.viewOrders') }}</router-link>
      </div>
      <div v-if="submitError" class="error submit-error">{{ submitError }}</div>

      <div class="card">
        <div class="card-header card-header-row">
          <h3 class="card-title">
            {{ t('restocking.recommendedItems') }} ({{ recommendations.length }})
          </h3>
          <button
            type="button"
            class="place-order-btn"
            :disabled="recommendations.length === 0 || submitting"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.placing') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="recommendations.length === 0" class="empty-note">
          {{ t('restocking.empty') }}
        </div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.productName') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th>{{ t('restocking.table.quantity') }}</th>
                <th>{{ t('restocking.table.unitCost') }}</th>
                <th>{{ t('restocking.table.lineTotal') }}</th>
                <th>{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="rec in recommendations" :key="rec.item_sku">
                <td>
                  <strong>{{ rec.item_sku }}</strong>
                </td>
                <td>{{ translateProductName(rec.item_name) }}</td>
                <td>
                  <span :class="['badge', trendBadgeClass(rec.trend)]">{{
                    t(`trends.${rec.trend}`)
                  }}</span>
                </td>
                <td>{{ rec.quantity }}</td>
                <td>{{ formatMoney(rec.unit_cost, 2) }}</td>
                <td>
                  <strong>{{ formatMoney(rec.lineTotal, 2) }}</strong>
                </td>
                <td>{{ t('restocking.days', { count: rec.lead_time_days }) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrencyWithDecimals } from '../utils/currency'

// Lower rank = higher restocking priority
const TREND_RANK = { increasing: 0, stable: 1, decreasing: 2 }

// Budget slider granularity (USD)
const BUDGET_STEP = 100

// Money is handled in integer cents to avoid floating-point overshoot of the budget
const toCents = (usd) => Math.round(usd * 100)

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, translateProductName } = useI18n()

    // NOTE: the global FilterBar filters (period, location, category, status) are intentionally
    // not used here: demand forecasts have no warehouse/category dimension to filter on.

    const loading = ref(true)
    const error = ref(null)
    const forecasts = ref([])
    // Budget is always held in USD; only the display is converted to the current currency
    const budget = ref(0)
    const submitting = ref(false)
    const submitError = ref(null)
    const submittedOrder = ref(null)

    // Recommended quantity = forecasted demand; skip items with nothing to order
    const withQuantity = computed(() =>
      forecasts.value
        .map((f) => ({ ...f, quantity: Math.round(f.forecasted_demand) }))
        .filter((f) => f.quantity > 0)
    )

    // Priority order: increasing demand first, then stable, then decreasing;
    // within a trend, the largest relative growth (forecast vs current) first.
    const candidates = computed(() => {
      const growth = (f) =>
        f.current_demand > 0 ? (f.forecasted_demand - f.current_demand) / f.current_demand : 0 // guard against division by zero
      return [...withQuantity.value].sort((a, b) => {
        const rankDiff = (TREND_RANK[a.trend] ?? 3) - (TREND_RANK[b.trend] ?? 3)
        if (rankDiff !== 0) return rankDiff
        return growth(b) - growth(a)
      })
    })

    // Slider max: cost of restocking every candidate, rounded up to the next step
    const maxBudget = computed(() => {
      const totalCents = candidates.value.reduce(
        (sum, c) => sum + c.quantity * toCents(c.unit_cost),
        0
      )
      return Math.ceil(totalCents / 100 / BUDGET_STEP) * BUDGET_STEP
    })

    // Greedy allocation in priority order. A line that fits the remaining budget is taken whole.
    // The first line that does not fit is partially filled (as many whole units as affordable,
    // if at least one) and allocation stops there, so lower-priority items are never funded ahead of it.
    const recommendations = computed(() => {
      let remainingCents = toCents(budget.value)
      const result = []
      for (const c of candidates.value) {
        const unitCents = toCents(c.unit_cost)
        if (unitCents <= 0) continue
        const fullCents = c.quantity * unitCents
        if (fullCents <= remainingCents) {
          result.push({ ...c, lineTotal: fullCents / 100 })
          remainingCents -= fullCents
        } else {
          const units = Math.floor(remainingCents / unitCents)
          if (units >= 1) {
            result.push({ ...c, quantity: units, lineTotal: (units * unitCents) / 100 })
          }
          break
        }
      }
      return result
    })

    const totalCost = computed(
      () => recommendations.value.reduce((sum, r) => sum + toCents(r.lineTotal), 0) / 100
    )
    const remainingBudget = computed(() => (toCents(budget.value) - toCents(totalCost.value)) / 100)
    const longestLeadTime = computed(() =>
      recommendations.value.reduce((max, r) => Math.max(max, r.lead_time_days), 0)
    )

    // Amounts are USD internally; convert for display according to the locale
    const formatMoney = (amount, decimals = 0) =>
      formatCurrencyWithDecimals(amount, currentCurrency.value, decimals)

    const trendBadgeClass = (trend) => {
      const map = { increasing: 'success', stable: 'info', decreasing: 'warning' }
      return map[trend] || 'info'
    }

    const loadData = async () => {
      try {
        loading.value = true
        error.value = null
        forecasts.value = await api.getDemandForecasts()
        // Default to 50% of the max, rounded to the slider step (set once, after data loads)
        budget.value = Math.round(maxBudget.value / 2 / BUDGET_STEP) * BUDGET_STEP
      } catch (err) {
        error.value = 'Failed to load demand forecasts: ' + err.message
      } finally {
        loading.value = false
      }
    }

    const placeOrder = async () => {
      if (recommendations.value.length === 0 || submitting.value) return
      submitting.value = true
      submitError.value = null
      submittedOrder.value = null
      try {
        submittedOrder.value = await api.createRestockingOrder({
          budget: budget.value,
          items: recommendations.value.map((r) => ({ item_sku: r.item_sku, quantity: r.quantity }))
        })
      } catch (err) {
        // Show the server's explanation (e.g. over budget / unknown SKU) when available
        submitError.value = err.response?.data?.detail || t('restocking.error')
      } finally {
        submitting.value = false
      }
    }

    onMounted(loadData)

    return {
      t,
      loading,
      error,
      budget,
      maxBudget,
      recommendations,
      totalCost,
      remainingBudget,
      longestLeadTime,
      submitting,
      submitError,
      submittedOrder,
      formatMoney,
      trendBadgeClass,
      translateProductName,
      placeOrder
    }
  }
}
</script>

<style scoped>
.filters-note {
  font-size: 0.813rem;
  color: #64748b;
}

.budget-card {
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.budget-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 0.75rem;
}

.budget-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.budget-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #0f172a;
}

.budget-slider {
  width: 100%;
  accent-color: #0f172a;
}

.budget-scale {
  display: flex;
  justify-content: space-between;
  font-size: 0.813rem;
  color: #64748b;
}

.card-header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.place-order-btn {
  background: #0f172a;
  color: white;
  border: none;
  border-radius: 6px;
  padding: 0.5rem 1.25rem;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
}

.place-order-btn:hover:not(:disabled) {
  background: #1e293b;
}

.place-order-btn:disabled {
  background: #cbd5e1;
  cursor: not-allowed;
}

.success-message {
  background: #d1fae5;
  border: 1px solid #10b981;
  color: #065f46;
  border-radius: 8px;
  padding: 0.75rem 1rem;
  margin-bottom: 1.5rem;
}

.success-message a {
  margin-left: 0.5rem;
  color: #065f46;
  font-weight: 600;
  text-decoration: underline;
}

.submit-error {
  margin-bottom: 1.5rem;
}

.empty-note {
  padding: 1rem 1.5rem 1.5rem;
  color: #64748b;
}
</style>
