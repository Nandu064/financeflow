import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/',
    name: 'Landing',
    component: () => import('@/pages/LandingPage.vue'),
    meta: { title: 'FinanceFlow — Personal Cashflow Intelligence', public: true },
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/pages/LoginPage.vue'),
    meta: { title: 'Sign In — FinanceFlow', public: true },
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/pages/DashboardPage.vue'),
    meta: { title: 'Dashboard — FinanceFlow' },
  },
  {
    path: '/transactions',
    name: 'Transactions',
    component: () => import('@/pages/TransactionsPage.vue'),
    meta: { title: 'Transactions — FinanceFlow' },
  },
  {
    path: '/budget',
    name: 'Budget',
    component: () => import('@/pages/BudgetPage.vue'),
    meta: { title: 'Budget Planner — FinanceFlow' },
  },
  {
    path: '/recurring',
    name: 'Recurring',
    component: () => import('@/pages/RecurringPage.vue'),
    meta: { title: 'Recurring Payments — FinanceFlow' },
  },
  {
    path: '/insights',
    name: 'Insights',
    component: () => import('@/pages/InsightsPage.vue'),
    meta: { title: 'Insights — FinanceFlow' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach((to, _from, next) => {
  document.title = (to.meta.title as string) || 'FinanceFlow'

  const auth = useAuthStore()
  if (auth.isAuthenticated && (to.path === '/' || to.path === '/login')) {
    next('/dashboard')
  } else if (!to.meta.public && !auth.isAuthenticated) {
    next('/login')
  } else {
    next()
  }
})

export default router
