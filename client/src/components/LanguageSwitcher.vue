<template>
  <div class="language-switcher" :class="{ compact }">
    <button
      class="language-button"
      :aria-label="`${t('nav.language')}: ${localeName}`"
      aria-haspopup="menu"
      :aria-expanded="String(isDropdownOpen)"
      :title="compact ? localeName : null"
      @click="toggleDropdown"
      @blur="handleBlur"
    >
      <svg width="20" height="20" viewBox="0 0 20 20" fill="none" class="globe-icon">
        <circle cx="10" cy="10" r="7.5" stroke="currentColor" stroke-width="1.5" />
        <path d="M3 10H17" stroke="currentColor" stroke-width="1.5" />
        <path
          d="M10 3C10 3 7.5 5.5 7.5 10C7.5 14.5 10 17 10 17"
          stroke="currentColor"
          stroke-width="1.5"
        />
        <path
          d="M10 3C10 3 12.5 5.5 12.5 10C12.5 14.5 10 17 10 17"
          stroke="currentColor"
          stroke-width="1.5"
        />
      </svg>
      <span class="language-label">{{ localeName }}</span>
      <svg
        class="chevron"
        :class="{ 'chevron-open': isDropdownOpen }"
        width="16"
        height="16"
        viewBox="0 0 16 16"
        fill="none"
      >
        <path d="M4 6L8 10L12 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
      </svg>
    </button>

    <div v-if="isDropdownOpen" class="dropdown-menu">
      <button
        v-for="locale in availableLocales"
        :key="locale"
        class="dropdown-item"
        :class="{ active: currentLocale === locale }"
        @mousedown.prevent="selectLanguage(locale)"
      >
        <span class="language-name">{{ getLanguageName(locale) }}</span>
        <svg
          v-if="currentLocale === locale"
          width="18"
          height="18"
          viewBox="0 0 18 18"
          fill="none"
          class="check-icon"
        >
          <path
            d="M4 9L7.5 12.5L14 6"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
        </svg>
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useI18n } from '../composables/useI18n'

const props = defineProps({
  // Icon-rail mode: hide the label/chevron and open the dropdown beside the rail.
  compact: { type: Boolean, default: false }
})

const { t, currentLocale, setLocale, availableLocales, localeName } = useI18n()

const isDropdownOpen = ref(false)

const languageNames = {
  en: 'English',
  ja: '日本語'
}

const getLanguageName = (locale) => {
  return languageNames[locale] || locale
}

const toggleDropdown = () => {
  isDropdownOpen.value = !isDropdownOpen.value
}

const handleBlur = () => {
  // Delay to allow mousedown events on dropdown items to fire first
  setTimeout(() => {
    isDropdownOpen.value = false
  }, 200)
}

const selectLanguage = (locale) => {
  setLocale(locale)
  isDropdownOpen.value = false
}
</script>

<style scoped>
.language-switcher {
  position: relative;
}

/* Sits on the dark sidebar: ghost button, light text. */
.language-button {
  width: 100%;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: 40px;
  padding: 0 var(--space-3);
  background: none;
  border: none;
  border-radius: var(--radius-control);
  cursor: pointer;
  transition:
    background-color 0.15s ease,
    color 0.15s ease;
  font-family: inherit;
  font-size: var(--text-base);
  font-weight: 500;
  color: var(--color-sidebar-text);
}

.language-button:hover {
  background: var(--color-sidebar-hover);
  color: var(--color-sidebar-active);
}

/* Same amber ring as the nav items so keyboard focus is visible on the dark sidebar. */
.language-button:focus-visible {
  background: var(--color-sidebar-hover);
  color: var(--color-sidebar-active);
  outline: 2px solid var(--color-amber);
  outline-offset: -2px;
}

.globe-icon {
  flex-shrink: 0;
}

.language-label {
  flex: 1;
  text-align: left;
  white-space: nowrap;
}

.chevron {
  transition: transform 0.2s ease;
  flex-shrink: 0;
}

/* Dropdowns open upward because the switcher lives at the bottom of the sidebar. */
.chevron-open {
  transform: rotate(180deg);
}

.compact .language-button {
  justify-content: center;
  padding: 0;
}

.compact .language-label,
.compact .chevron {
  display: none;
}

.dropdown-menu {
  position: absolute;
  bottom: calc(100% + 0.5rem);
  left: 0;
  min-width: 180px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-card);
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.18);
  z-index: 1000;
  overflow: hidden;
}

/* Rail mode: open to the right of the rail, bottom-aligned with the button. */
.compact .dropdown-menu {
  bottom: 0;
  /* The trigger is inset by the sidebar's 12px padding, so 100% stops short of the rail edge:
     add that padding back, plus an 8px gap, or the menu looks glued to the rail. */
  left: calc(100% + var(--space-3) + var(--space-2));
}

.dropdown-item {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  background: none;
  border: none;
  text-align: left;
  cursor: pointer;
  transition: background 0.15s ease;
  font-family: inherit;
  font-size: var(--text-base);
  font-weight: 500;
  color: #334155;
}

.dropdown-item:hover {
  background: #f8fafc;
}

.dropdown-item.active {
  background: #eff6ff;
  color: var(--color-primary);
}

.language-name {
  flex: 1;
}

.check-icon {
  color: var(--color-primary);
  flex-shrink: 0;
}
</style>
