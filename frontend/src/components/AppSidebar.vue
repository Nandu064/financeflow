<template>
  <aside
    class="app-sidebar"
    :class="{ collapsed: isCollapsed }"
    role="navigation"
    aria-label="Main navigation"
  >
    <!-- Header: Logo + toggle -->
    <div class="sidebar-header">
      <Transition name="fade-label">
        <AppLogo v-if="!isCollapsed" :width="150" :height="36" :light="true" class="sidebar-logo" />
        <span v-else class="sidebar-icon-mark" aria-hidden="true">
          <svg width="28" height="28" viewBox="0 0 48 48" fill="none">
            <rect x="4" y="8" width="4" height="32" fill="white" rx="2" />
            <rect x="4" y="8" width="16" height="4" fill="white" rx="2" />
            <rect x="4" y="22" width="12" height="4" fill="#1A9974" rx="2" />
            <rect x="26" y="8" width="4" height="32" fill="white" rx="2" />
            <rect x="26" y="8" width="16" height="4" fill="white" rx="2" />
            <rect x="26" y="22" width="12" height="4" fill="#1A9974" rx="2" />
          </svg>
        </span>
      </Transition>

      <button
        class="toggle-btn"
        @click="toggle"
        :aria-label="isCollapsed ? 'Expand sidebar' : 'Collapse sidebar'"
        :title="isCollapsed ? 'Expand' : 'Collapse'"
      >
        <svg
          width="16"
          height="16"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2.5"
          :style="{
            transform: isCollapsed ? 'rotate(180deg)' : 'none',
            transition: 'transform 0.25s ease',
          }"
          aria-hidden="true"
        >
          <polyline points="15 18 9 12 15 6" />
        </svg>
      </button>
    </div>

    <!-- Nav items -->
    <nav class="sidebar-nav">
      <router-link
        v-for="item in navItems"
        :key="item.path"
        :to="item.path"
        class="nav-item"
        :class="{ active: $route.path === item.path }"
        :aria-current="$route.path === item.path ? 'page' : undefined"
        :aria-label="isCollapsed ? item.label : undefined"
        :title="isCollapsed ? item.label : undefined"
      >
        <span class="nav-icon" v-html="item.icon" aria-hidden="true"></span>
        <Transition name="fade-label">
          <span v-if="!isCollapsed" class="nav-label">{{ item.label }}</span>
        </Transition>
        <!-- Tooltip when collapsed -->
        <span v-if="isCollapsed" class="nav-tooltip" role="tooltip">{{ item.label }}</span>
      </router-link>
    </nav>

    <!-- Footer -->
    <div class="sidebar-footer">
      <div v-if="authStore.user" class="user-info" :class="{ compact: isCollapsed }">
        <div
          class="user-avatar"
          :title="isCollapsed ? authStore.user.fullName || authStore.user.email : undefined"
          aria-hidden="true"
        >
          {{ initials }}
        </div>
        <Transition name="fade-label">
          <div v-if="!isCollapsed" class="user-details">
            <div class="user-name">{{ authStore.user.fullName || 'User' }}</div>
            <div class="user-email">{{ authStore.user.email }}</div>
          </div>
        </Transition>
        <!-- Tooltip when collapsed -->
        <span v-if="isCollapsed" class="nav-tooltip user-tooltip" role="tooltip">
          {{ authStore.user.fullName || authStore.user.email }}
        </span>
      </div>

      <button v-if="!isCollapsed" class="logout-btn" @click="logout" aria-label="Sign out">
        <svg
          width="15"
          height="15"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          aria-hidden="true"
        >
          <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
          <polyline points="16 17 21 12 16 7" />
          <line x1="21" y1="12" x2="9" y2="12" />
        </svg>
        Sign out
      </button>

      <button v-else class="logout-icon-btn" @click="logout" aria-label="Sign out" title="Sign out">
        <svg
          width="16"
          height="16"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          aria-hidden="true"
        >
          <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
          <polyline points="16 17 21 12 16 7" />
          <line x1="21" y1="12" x2="9" y2="12" />
        </svg>
        <span class="nav-tooltip" role="tooltip">Sign out</span>
      </button>
    </div>
  </aside>
</template>

<script setup lang="ts">
  import { computed } from 'vue'
  import { useRouter } from 'vue-router'
  import { useAuthStore } from '@/stores/auth'
  import { useSidebar } from '@/composables/useSidebar'
  import AppLogo from './AppLogo.vue'

  const authStore = useAuthStore()
  const router = useRouter()
  const { isCollapsed, toggle } = useSidebar()

  const initials = computed(() => {
    const name = authStore.user?.fullName || authStore.user?.email || '?'
    return name.slice(0, 2).toUpperCase()
  })

  function logout() {
    authStore.logout()
    router.push('/login')
  }

  const navItems = [
    {
      path: '/dashboard',
      label: 'Dashboard',
      icon: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>`,
    },
    {
      path: '/transactions',
      label: 'Transactions',
      icon: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>`,
    },
    {
      path: '/budget',
      label: 'Budget',
      icon: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>`,
    },
    {
      path: '/recurring',
      label: 'Recurring',
      icon: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>`,
    },
    {
      path: '/insights',
      label: 'Insights',
      icon: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>`,
    },
  ]
</script>

<style scoped>
  /* ── Sidebar shell ─────────────────────────────────────────────────────────── */
  .app-sidebar {
    width: 240px;
    background: var(--navy);
    position: fixed;
    top: 0;
    left: 0;
    height: 100%;
    display: flex;
    flex-direction: column;
    z-index: 100;
    transition: width 0.25s ease;
    /* No overflow: hidden — tooltips must spill outside the sidebar */
  }

  .app-sidebar.collapsed {
    width: 64px;
  }

  @media (max-width: 768px) {
    .app-sidebar {
      display: none;
    }
  }

  /* ── Header ────────────────────────────────────────────────────────────────── */
  .sidebar-header {
    padding: 18px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    min-height: 68px;
    flex-shrink: 0;
  }

  .sidebar-logo {
    flex-shrink: 0;
  }

  .sidebar-icon-mark {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 36px;
  }

  .toggle-btn {
    width: 28px;
    height: 28px;
    min-width: 28px;
    border-radius: 6px;
    background: rgba(255, 255, 255, 0.08);
    border: none;
    color: rgba(255, 255, 255, 0.6);
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    transition:
      background 150ms,
      color 150ms;
  }
  .toggle-btn:hover {
    background: rgba(255, 255, 255, 0.16);
    color: white;
  }

  /* ── Nav ───────────────────────────────────────────────────────────────────── */
  .sidebar-nav {
    flex: 1;
    padding: 12px 8px;
    display: flex;
    flex-direction: column;
    gap: 2px;
    overflow-y: auto;
    overflow-x: hidden;
  }

  .nav-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 10px;
    border-radius: var(--radius);
    color: rgba(255, 255, 255, 0.6);
    font-size: 14px;
    font-weight: 500;
    text-decoration: none;
    transition:
      background 150ms,
      color 150ms;
    white-space: nowrap;
    position: relative;
    min-height: 44px;
  }
  .nav-item:hover {
    background: rgba(255, 255, 255, 0.08);
    color: white;
    text-decoration: none;
  }
  .nav-item.active {
    background: rgba(255, 255, 255, 0.12);
    color: white;
  }

  .nav-icon {
    display: flex;
    align-items: center;
    flex-shrink: 0;
    width: 20px;
  }
  .nav-label {
    overflow: hidden;
  }

  /* Collapsed: center icons */
  .collapsed .nav-item {
    justify-content: center;
    padding: 10px 0;
  }
  .collapsed .nav-icon {
    width: 20px;
    margin: 0;
  }

  /* ── Tooltips (only in collapsed state) ───────────────────────────────────── */
  .nav-tooltip {
    position: absolute;
    left: calc(100% + 12px);
    top: 50%;
    transform: translateY(-50%);
    background: var(--gray-900);
    color: white;
    font-size: 12px;
    font-weight: 500;
    padding: 5px 10px;
    border-radius: 6px;
    white-space: nowrap;
    pointer-events: none;
    opacity: 0;
    visibility: hidden;
    transition:
      opacity 150ms ease,
      visibility 150ms ease;
    z-index: 200;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.25);
  }
  .nav-tooltip::before {
    content: '';
    position: absolute;
    right: 100%;
    top: 50%;
    transform: translateY(-50%);
    border: 5px solid transparent;
    border-right-color: var(--gray-900);
  }

  .nav-item:hover .nav-tooltip,
  .user-info:hover .nav-tooltip,
  .logout-icon-btn:hover .nav-tooltip {
    opacity: 1;
    visibility: visible;
  }

  /* ── Footer ────────────────────────────────────────────────────────────────── */
  .sidebar-footer {
    padding: 12px 8px;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    flex-direction: column;
    gap: 8px;
    flex-shrink: 0;
  }

  .user-info {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px;
    border-radius: var(--radius);
    cursor: default;
    transition: background 150ms;
    position: relative;
    min-height: 44px;
  }
  .user-info:hover {
    background: rgba(255, 255, 255, 0.06);
  }
  .user-info.compact {
    justify-content: center;
    padding: 8px 0;
  }

  .user-avatar {
    width: 32px;
    height: 32px;
    min-width: 32px;
    border-radius: 50%;
    background: rgba(26, 153, 116, 0.4);
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 600;
  }
  .user-name {
    font-size: 13px;
    font-weight: 500;
    color: white;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .user-email {
    font-size: 11px;
    color: rgba(255, 255, 255, 0.4);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .user-details {
    min-width: 0;
    flex: 1;
  }

  .user-tooltip {
    top: 50%;
    transform: translateY(-50%);
    left: calc(100% + 12px);
  }

  /* Logout buttons */
  .logout-btn {
    display: flex;
    align-items: center;
    gap: 8px;
    background: transparent;
    color: rgba(255, 255, 255, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.1);
    padding: 8px 12px;
    border-radius: var(--radius);
    width: 100%;
    justify-content: center;
    font-size: 13px;
    font-family: var(--font-sans);
    cursor: pointer;
    transition:
      color 150ms,
      border-color 150ms;
    min-height: 40px;
  }
  .logout-btn:hover {
    color: white;
    border-color: rgba(255, 255, 255, 0.25);
  }

  .logout-icon-btn {
    width: 44px;
    height: 40px;
    margin: 0 auto;
    background: transparent;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: var(--radius);
    color: rgba(255, 255, 255, 0.5);
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    transition:
      color 150ms,
      border-color 150ms;
  }
  .logout-icon-btn:hover {
    color: white;
    border-color: rgba(255, 255, 255, 0.25);
  }

  /* ── Transitions ───────────────────────────────────────────────────────────── */
  .fade-label-enter-active {
    transition:
      opacity 0.15s ease 0.1s,
      transform 0.15s ease 0.1s;
  }
  .fade-label-leave-active {
    transition:
      opacity 0.1s ease,
      transform 0.1s ease;
  }
  .fade-label-enter-from {
    opacity: 0;
    transform: translateX(-6px);
  }
  .fade-label-leave-to {
    opacity: 0;
    transform: translateX(-4px);
  }
</style>
