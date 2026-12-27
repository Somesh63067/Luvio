<template>
  <div class="d-flex min-vh-100" style="background: #f6f4fa">
    <aside class="app-sidebar d-none d-lg-flex">
      <div class="mb-4 px-2">
        <LuvioLogo :size="32" :text-size="20" />
        <div class="small fw-semibold text-muted mt-1 ps-1">Admin Console</div>
      </div>

      <nav class="flex-grow-1">
        <router-link to="/admin" exact-active-class="active" class="app-nav-link">
          <i class="bi bi-speedometer2"></i><span>Overview</span>
        </router-link>
        <router-link to="/admin/users" class="app-nav-link">
          <i class="bi bi-people"></i><span>Users</span>
        </router-link>
        <router-link to="/admin/reports" class="app-nav-link">
          <i class="bi bi-flag"></i><span>Reports</span>
        </router-link>
        <router-link to="/admin/photos" class="app-nav-link">
          <i class="bi bi-images"></i><span>Photo Moderation</span>
        </router-link>
        <router-link to="/admin/verifications" class="app-nav-link">
          <i class="bi bi-patch-check"></i><span>Verifications</span>
        </router-link>
        <router-link to="/admin/subscriptions" class="app-nav-link">
          <i class="bi bi-credit-card"></i><span>Subscriptions</span>
        </router-link>
        <router-link to="/admin/activity" class="app-nav-link">
          <i class="bi bi-activity"></i><span>Activity Log</span>
        </router-link>
      </nav>

      <div class="mt-auto">
        <router-link to="/app/discover" class="btn btn-luvio-outline w-100 py-2">
          <i class="bi bi-arrow-left"></i> Back to Luvio
        </router-link>
      </div>
    </aside>

    <div class="flex-grow-1 min-w-0 d-flex flex-column">
      <header class="bg-white border-bottom px-4 py-3 d-flex align-items-center justify-content-between">
        <div class="d-flex align-items-center gap-3">
          <span class="badge rounded-pill bg-luvio-gradient px-3 py-2">Administrator</span>
          <span class="small text-muted d-none d-sm-inline">Server-side role verified</span>
        </div>
        <div class="d-flex align-items-center gap-2">
          <router-link to="/app/discover" class="btn btn-sm btn-luvio-outline d-lg-none">App</router-link>
          <span class="small fw-semibold">{{ auth.user?.full_name }}</span>
        </div>
      </header>
      <main class="flex-grow-1 p-3 p-lg-4">
        <slot />
      </main>
    </div>
  </div>
</template>

<script setup>
import LuvioLogo from '@/components/LuvioLogo.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
</script>
