<template>
  <div class="app-shell" :class="{ 'is-collapsed': collapsed }">
    <aside class="sidebar">
      <div class="brand">
        <span class="brand-mark" aria-hidden="true">{{ brandInitial }}</span>
        <div class="brand-text">
          <h1>{{ t('nav.companyName') }}</h1>
          <span class="subtitle">{{ t('nav.subtitle') }}</span>
        </div>
      </div>

      <nav class="nav-list" :aria-label="t('nav.primary')">
        <router-link
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="nav-item"
          :title="collapsed ? item.label : null"
        >
          <AppIcon :name="item.icon" />
          <span class="nav-label">{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <LanguageSwitcher :compact="collapsed" />
        <ProfileMenu
          :compact="collapsed"
          @show-profile-details="showProfileDetails = true"
          @show-tasks="showTasks = true"
        />
        <button
          type="button"
          class="collapse-btn"
          :aria-expanded="String(!collapsed)"
          :aria-label="t('nav.collapseSidebar')"
          :title="collapsed ? t('nav.expandSidebar') : t('nav.collapseSidebar')"
          @click="toggleSidebar"
        >
          <AppIcon :name="collapsed ? 'chevrons-right' : 'chevrons-left'" />
          <span class="nav-label">{{ t('nav.collapseSidebar') }}</span>
        </button>
      </div>
    </aside>

    <div class="workspace">
      <FilterBar />
      <main class="main-content">
        <router-view />
      </main>
    </div>

    <ProfileDetailsModal :is-open="showProfileDetails" @close="showProfileDetails = false" />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'
import AppIcon from './components/AppIcon.vue'

const SIDEBAR_KEY = 'sidebarCollapsed'

export default {
  name: 'App',
  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher,
    AppIcon
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // Sidebar collapse: a saved choice wins; otherwise default to the icon rail on narrow screens.
    const readCollapsed = () => {
      try {
        const saved = localStorage.getItem(SIDEBAR_KEY)
        if (saved !== null) return saved === 'true'
      } catch (e) {
        /* storage unavailable: fall through to the viewport default */
      }
      // Same breakpoint as the CSS (max-width: 900px) so JS and CSS agree at exactly 900px.
      return typeof window !== 'undefined' && window.matchMedia('(max-width: 900px)').matches
    }
    const collapsed = ref(readCollapsed())
    const toggleSidebar = () => {
      collapsed.value = !collapsed.value
      try {
        localStorage.setItem(SIDEBAR_KEY, String(collapsed.value))
      } catch (e) {
        /* persistence is best effort */
      }
    }

    // Same 7 routes and order as before.
    const navItems = computed(() => [
      { to: '/', icon: 'home', label: t('nav.overview') },
      { to: '/inventory', icon: 'box', label: t('nav.inventory') },
      { to: '/orders', icon: 'clipboard', label: t('nav.orders') },
      { to: '/spending', icon: 'wallet', label: t('nav.finance') },
      { to: '/demand', icon: 'trending-up', label: t('nav.demandForecast') },
      { to: '/restocking', icon: 'truck', label: t('nav.restocking') },
      { to: '/reports', icon: 'file-text', label: t('nav.reports') }
    ])
    const brandInitial = computed(() => (t('nav.companyName') || 'A').trim().charAt(0))

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some((t) => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex((t) => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter((t) => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find((t) => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex((t) => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(loadTasks)

    return {
      t,
      collapsed,
      toggleSidebar,
      navItems,
      brandInitial,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>

<style>
/* Design tokens. Amber is reserved for sidebar chrome: yellow already means "warning" in badges. */
:root {
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;

  --font-sans: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  --text-xs: 12px;
  --text-sm: 13px;
  --text-base: 14px;
  --text-lg: 16px;
  --text-2xl: 24px;

  --radius-card: 8px;
  --radius-control: 6px;

  --color-sidebar: #0f172a;
  --color-sidebar-text: #94a3b8;
  --color-sidebar-active: #f8fafc;
  --color-sidebar-hover: #1e293b;
  --color-amber: #f59e0b;
  --color-canvas: #f1f5f9;
  --color-surface: #ffffff;
  --color-border: #e2e8f0;
  --color-ink: #0f172a;
  --color-muted: #64748b;
  --color-primary: #2563eb;

  --sidebar-width: 248px;
  --sidebar-width-collapsed: 72px;
  --content-max: 1360px;
  --gutter: 32px;
}

@media (max-width: 900px) {
  :root {
    --gutter: 16px;
  }
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    transition: none !important;
    animation: none !important;
  }
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: var(--font-sans);
  font-size: var(--text-base);
  background: var(--color-canvas);
  color: var(--color-ink);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* Shell: sidebar + workspace. minmax(0, 1fr) lets the workspace shrink below its content's
   min width, so wide tables scroll inside their card instead of blowing out the page. */
.app-shell {
  display: grid;
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr);
  min-height: 100vh;
  transition: grid-template-columns 0.2s ease;
}

.app-shell.is-collapsed {
  grid-template-columns: var(--sidebar-width-collapsed) minmax(0, 1fr);
}

/* No overflow on .sidebar: the footer dropdowns extend outside it and would be clipped.
   Label clipping is done on .nav-item instead. */
.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  height: 100dvh;
  z-index: 110;
  display: flex;
  flex-direction: column;
  background: var(--color-sidebar);
  color: var(--color-sidebar-text);
  padding: var(--space-4) var(--space-3);
}

.brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-1) var(--space-2) var(--space-5);
  min-height: 56px;
}

.brand-mark {
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-control);
  background: var(--color-sidebar-hover);
  border: 1px solid #334155;
  color: var(--color-sidebar-active);
  font-weight: 600;
  font-size: var(--text-lg);
}

.brand-text {
  min-width: 0;
}

.brand-text h1 {
  font-size: var(--text-base);
  font-weight: 600;
  color: var(--color-sidebar-active);
  letter-spacing: -0.01em;
  line-height: 1.25;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.subtitle {
  display: block;
  font-size: var(--text-xs);
  color: var(--color-sidebar-text);
  line-height: 1.3;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.nav-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  flex: 1;
  min-height: 0;
  /* On short viewports the links scroll so the footer (and collapse toggle) never fall below the fold.
     Only the link list scrolls: the footer dropdowns live outside it and stay unclipped. */
  overflow-y: auto;
}

.nav-item,
.collapse-btn {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: 40px;
  padding: 0 var(--space-3);
  border: none;
  border-radius: var(--radius-control);
  background: none;
  color: var(--color-sidebar-text);
  font-family: inherit;
  font-size: var(--text-base);
  font-weight: 500;
  text-decoration: none;
  white-space: nowrap;
  cursor: pointer;
  /* Clip long labels here (not on .sidebar) so dropdowns stay visible. */
  overflow: hidden;
  transition:
    background-color 0.15s ease,
    color 0.15s ease;
}

.nav-item:hover,
.collapse-btn:hover {
  background: var(--color-sidebar-hover);
  color: var(--color-sidebar-active);
}

.nav-item:focus-visible,
.collapse-btn:focus-visible {
  outline: 2px solid var(--color-amber);
  outline-offset: -2px;
}

/* Active state driven by router-link's aria-current, which Vue Router sets only on the
   exact-active link, so Overview ("/") is not lit on other pages. */
.nav-item[aria-current='page'] {
  color: var(--color-sidebar-active);
  background: var(--color-sidebar-hover);
}

.nav-item[aria-current='page']::before {
  content: '';
  position: absolute;
  left: 0;
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: 0 2px 2px 0;
  background: var(--color-amber);
}

.nav-item[aria-current='page'] .app-icon {
  color: var(--color-amber);
}

.nav-label {
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding-top: var(--space-3);
  border-top: 1px solid #1e293b;
  flex-shrink: 0;
}

/* Collapsed rail: labels are visually hidden but stay in the accessibility tree
   (not display:none), and the brand text collapses to the letter mark. */
.is-collapsed .nav-label,
.is-collapsed .brand-text {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}

.is-collapsed .nav-item,
.is-collapsed .collapse-btn {
  justify-content: center;
  padding: 0;
}

.is-collapsed .brand {
  justify-content: center;
  padding-left: 0;
  padding-right: 0;
}

.workspace {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.main-content {
  flex: 1;
  width: 100%;
  max-width: calc(var(--content-max) + 2 * var(--gutter));
  padding: var(--space-6) var(--gutter) var(--space-8);
}

.page-header {
  margin-bottom: var(--space-6);
}

.page-header h2 {
  font-size: var(--text-2xl);
  font-weight: 600;
  color: var(--color-ink);
  margin-bottom: var(--space-1);
  letter-spacing: -0.02em;
}

.page-header p {
  color: var(--color-muted);
  font-size: var(--text-base);
}

.num,
td,
.stat-value {
  font-variant-numeric: tabular-nums;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--space-4);
  margin-bottom: var(--space-6);
}

/* Flat tiles: surface + border, no shadow. */
.stat-card {
  background: var(--color-surface);
  padding: var(--space-5);
  border-radius: var(--radius-card);
  border: 1px solid var(--color-border);
}

.stat-label {
  color: var(--color-muted);
  font-size: var(--text-sm);
  font-weight: 500;
  margin-bottom: var(--space-2);
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: var(--color-ink);
  letter-spacing: -0.02em;
}

.stat-card.warning .stat-value {
  color: #ea580c;
}

.stat-card.success .stat-value {
  color: #059669;
}

.stat-card.danger .stat-value {
  color: #dc2626;
}

.stat-card.info .stat-value {
  color: var(--color-primary);
}

.card {
  background: var(--color-surface);
  border-radius: var(--radius-card);
  padding: var(--space-5);
  border: 1px solid var(--color-border);
  margin-bottom: var(--space-5);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
  margin-bottom: var(--space-4);
  padding-bottom: var(--space-3);
  border-bottom: 1px solid var(--color-border);
}

.card-title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--color-ink);
  letter-spacing: -0.01em;
  margin: 0;
}

.table-container {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: #f8fafc;
  border-top: 1px solid var(--color-border);
  border-bottom: 1px solid var(--color-border);
}

/* Sentence case, not tracked all-caps. */
th {
  text-align: left;
  padding: var(--space-2) var(--space-3);
  font-weight: 600;
  color: var(--color-muted);
  font-size: var(--text-xs);
}

td {
  padding: var(--space-2) var(--space-3);
  border-top: 1px solid #f1f5f9;
  color: #334155;
  font-size: var(--text-base);
}

tbody tr {
  transition: background-color 0.15s ease;
}

tbody tr:hover {
  background: #f8fafc;
}

.badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: var(--radius-control);
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.badge.success {
  background: #d1fae5;
  color: #065f46;
}

.badge.warning {
  background: #fed7aa;
  color: #92400e;
}

.badge.danger {
  background: #fecaca;
  color: #991b1b;
}

.badge.info {
  background: #dbeafe;
  color: #1e40af;
}

.badge.increasing {
  background: #d1fae5;
  color: #065f46;
}

.badge.decreasing {
  background: #fecaca;
  color: #991b1b;
}

.badge.stable {
  background: #e0e7ff;
  color: #3730a3;
}

.badge.high {
  background: #fecaca;
  color: #991b1b;
}

.badge.medium {
  background: #fed7aa;
  color: #92400e;
}

.badge.low {
  background: #dbeafe;
  color: #1e40af;
}

.loading {
  text-align: center;
  padding: var(--space-8);
  color: var(--color-muted);
  font-size: var(--text-base);
}

.error {
  background: #fef2f2;
  border: 1px solid #fecaca;
  color: #991b1b;
  padding: 1rem;
  border-radius: var(--radius-card);
  margin: var(--space-4) 0;
  font-size: var(--text-base);
}
</style>
