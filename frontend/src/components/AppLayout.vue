<template>
  <div class="app-layout" :class="{ 'sidebar-collapsed': isCollapsed }">
    <AppSidebar />
    <main class="app-main" :class="{ 'no-scroll': noScroll }" id="main-content" tabindex="-1">
      <slot />
    </main>
    <!-- Mobile bottom nav -->
    <nav class="mobile-bottom-nav" role="navigation" aria-label="Mobile navigation">
      <router-link
        v-for="item in mobileItems"
        :key="item.path"
        :to="item.path"
        class="mobile-nav-item"
        :class="{ active: $route.path === item.path }"
        :aria-current="$route.path === item.path ? 'page' : undefined"
        :aria-label="item.label"
      >
        <span v-html="item.icon" aria-hidden="true"></span>
        <span class="mobile-nav-label">{{ item.label }}</span>
      </router-link>
    </nav>
  </div>
</template>

<script setup lang="ts">
  import AppSidebar from './AppSidebar.vue'
  import { useSidebar } from '@/composables/useSidebar'

  defineProps<{ noScroll?: boolean }>()

  const { isCollapsed } = useSidebar()

  const mobileItems = [
    {
      path: '/dashboard',
      label: 'Dashboard',
      icon: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>`,
    },
    {
      path: '/transactions',
      label: 'Txns',
      icon: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>`,
    },
    {
      path: '/budget',
      label: 'Budget',
      icon: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>`,
    },
    {
      path: '/insights',
      label: 'Insights',
      icon: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>`,
    },
    {
      path: '/recurring',
      label: 'Recurring',
      icon: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>`,
    },
  ]
</script>

<style scoped>
  .mobile-bottom-nav {
    display: none;
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    background: white;
    border-top: 1px solid var(--gray-200);
    z-index: 100;
    padding-bottom: env(safe-area-inset-bottom);
  }

  .mobile-nav-item {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 3px;
    padding: 10px 4px;
    color: var(--gray-500);
    text-decoration: none;
    transition: color var(--transition);
    min-height: 56px;
    justify-content: center;
  }
  .mobile-nav-item.active {
    color: var(--slate-blue);
  }
  .mobile-nav-label {
    font-size: 10px;
    font-weight: 500;
  }

  @media (max-width: 768px) {
    .mobile-bottom-nav {
      display: flex;
    }
    .app-main {
      padding-bottom: 80px;
    }
  }
</style>
