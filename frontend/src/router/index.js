import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  { path: '/', name: 'landing', component: () => import('@/views/LandingView.vue') },
  { path: '/login', name: 'login', component: () => import('@/views/LoginView.vue'), meta: { guestOnly: true } },
  { path: '/register', name: 'register', component: () => import('@/views/RegisterView.vue'), meta: { guestOnly: true } },
  { path: '/forgot-password', name: 'forgot', component: () => import('@/views/ForgotPasswordView.vue') },
  { path: '/reset-password', name: 'reset', component: () => import('@/views/ResetPasswordView.vue') },
  { path: '/legal/:doc', name: 'legal', component: () => import('@/views/LegalView.vue') },

  { path: '/onboarding', name: 'onboarding', component: () => import('@/views/OnboardingView.vue'), meta: { requiresAuth: true } },
  { path: '/app/discover', name: 'discover', component: () => import('@/views/DiscoverView.vue'), meta: { requiresAuth: true } },
  { path: '/app/matches', name: 'matches', component: () => import('@/views/MatchesView.vue'), meta: { requiresAuth: true } },
  { path: '/app/chat', name: 'chat', component: () => import('@/views/ChatView.vue'), meta: { requiresAuth: true } },
  { path: '/app/notifications', name: 'notifications', component: () => import('@/views/NotificationsView.vue'), meta: { requiresAuth: true } },
  { path: '/app/profile', name: 'profile', component: () => import('@/views/ProfileView.vue'), meta: { requiresAuth: true } },
  { path: '/app/settings', name: 'settings', component: () => import('@/views/SettingsView.vue'), meta: { requiresAuth: true } },
  { path: '/app/premium', name: 'premium', component: () => import('@/views/PremiumView.vue'), meta: { requiresAuth: true } },

  { path: '/admin', name: 'admin', component: () => import('@/views/admin/AdminOverviewView.vue'), meta: { requiresAuth: true, requiresAdmin: true } },
  { path: '/admin/users', name: 'admin-users', component: () => import('@/views/admin/AdminUsersView.vue'), meta: { requiresAuth: true, requiresAdmin: true } },
  { path: '/admin/reports', name: 'admin-reports', component: () => import('@/views/admin/AdminReportsView.vue'), meta: { requiresAuth: true, requiresAdmin: true } },
  { path: '/admin/photos', name: 'admin-photos', component: () => import('@/views/admin/AdminPhotosView.vue'), meta: { requiresAuth: true, requiresAdmin: true } },
  { path: '/admin/verifications', name: 'admin-verifications', component: () => import('@/views/admin/AdminVerificationsView.vue'), meta: { requiresAuth: true, requiresAdmin: true } },
  { path: '/admin/subscriptions', name: 'admin-subscriptions', component: () => import('@/views/admin/AdminSubscriptionsView.vue'), meta: { requiresAuth: true, requiresAdmin: true } },
  { path: '/admin/activity', name: 'admin-activity', component: () => import('@/views/admin/AdminActivityView.vue'), meta: { requiresAuth: true, requiresAdmin: true } },

  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to) {
    if (to.hash) return { el: to.hash, behavior: 'smooth' }
    return { top: 0 }
  },
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (!auth.initialized) {
    await Promise.all([auth.fetchHealth(), auth.fetchMe()])
  }

  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  if (to.meta.requiresAdmin && !auth.isAdmin) {
    return { path: '/app/discover' }
  }
  if (to.meta.guestOnly && auth.isAuthenticated) {
    return { path: auth.isAdmin ? '/admin' : '/app/discover' }
  }
  return true
})

export default router
