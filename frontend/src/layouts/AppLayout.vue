<template>
  <div class="app-shell">
    <div class="d-flex flex-grow-1">
      <!-- Desktop Sidebar -->
      <aside class="app-sidebar d-none d-lg-flex">
        <router-link to="/app/discover" class="mb-4 px-2">
          <LuvioLogo :size="34" :text-size="21" />
        </router-link>

        <nav class="flex-grow-1">
          <router-link to="/app/discover" class="app-nav-link">
            <i class="bi bi-compass"></i><span>Discover</span>
          </router-link>
          <router-link to="/app/matches" class="app-nav-link">
            <i class="bi bi-heart"></i><span>Matches & Likes</span>
          </router-link>
          <router-link to="/app/chat" class="app-nav-link">
            <i class="bi bi-chat-dots"></i><span class="flex-grow-1">Messages</span>
            <span v-if="realtime.unreadMessages" class="unread-pill">{{ realtime.unreadMessages }}</span>
          </router-link>
          <router-link to="/app/notifications" class="app-nav-link">
            <i class="bi bi-bell"></i><span class="flex-grow-1">Notifications</span>
            <span v-if="realtime.unreadNotifications" class="unread-pill">{{ realtime.unreadNotifications }}</span>
          </router-link>
          <router-link to="/app/profile" class="app-nav-link">
            <i class="bi bi-person-circle"></i><span>My Profile</span>
          </router-link>
          <router-link to="/app/premium" class="app-nav-link">
            <i class="bi bi-gem"></i><span>Luvio Plus</span>
          </router-link>
          <router-link to="/app/settings" class="app-nav-link">
            <i class="bi bi-shield-lock"></i><span>Safety & Settings</span>
          </router-link>
          <router-link v-if="auth.isAdmin" to="/admin" class="app-nav-link mt-3 border-top pt-3">
            <i class="bi bi-speedometer2 text-primary"></i><span>Admin Panel</span>
          </router-link>
        </nav>

        <!-- Current User Card -->
        <div class="mt-auto p-2 rounded-4 bg-luvio-soft">
          <div class="d-flex align-items-center gap-2 mb-2">
            <UserAvatar
              :src="auth.user?.primary_photo_url"
              :name="auth.user?.full_name"
              :seed="auth.user?.id"
              :size="38"
              online
            />
            <div class="overflow-hidden flex-grow-1">
              <div class="fw-semibold small text-truncate">{{ auth.user?.full_name }}</div>
              <div class="text-muted" style="font-size: 0.72rem">
                {{ auth.user?.completion_percentage || 0 }}% complete
              </div>
            </div>
          </div>
          <button class="btn btn-sm btn-luvio-outline w-100 py-1" @click="handleLogout">
            <i class="bi bi-box-arrow-right"></i> Logout
          </button>
        </div>
      </aside>

      <!-- Main Column -->
      <div class="flex-grow-1 d-flex flex-column min-w-0">
        <!-- Mobile Top Bar -->
        <header class="d-lg-none glass-nav sticky-top px-3 py-2 d-flex align-items-center justify-content-between">
          <router-link to="/app/discover"><LuvioLogo :size="30" :text-size="18" /></router-link>
          <div class="d-flex align-items-center gap-2">
            <router-link to="/app/notifications" class="position-relative text-dark p-1">
              <i class="bi bi-bell fs-5"></i>
              <span v-if="realtime.unreadNotifications" class="unread-pill position-absolute top-0 start-100 translate-middle">
                {{ realtime.unreadNotifications }}
              </span>
            </router-link>
            <router-link to="/app/settings" class="text-dark p-1">
              <i class="bi bi-gear fs-5"></i>
            </router-link>
          </div>
        </header>

        <main class="flex-grow-1 p-3 p-lg-4 pb-5 mb-5 mb-lg-0">
          <slot />
        </main>
      </div>
    </div>

    <!-- Mobile Bottom Nav -->
    <nav class="mobile-bottom-nav d-lg-none">
      <router-link to="/app/discover" class="mobile-nav-item">
        <i class="bi bi-compass"></i><span>Discover</span>
      </router-link>
      <router-link to="/app/matches" class="mobile-nav-item">
        <i class="bi bi-heart"></i><span>Matches</span>
      </router-link>
      <router-link to="/app/chat" class="mobile-nav-item">
        <i class="bi bi-chat-dots"></i><span>Chat</span>
        <span v-if="realtime.unreadMessages" class="unread-pill position-absolute top-0 end-0">
          {{ realtime.unreadMessages }}
        </span>
      </router-link>
      <router-link to="/app/profile" class="mobile-nav-item">
        <i class="bi bi-person"></i><span>Profile</span>
      </router-link>
    </nav>

    <CallOverlay />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import CallOverlay from '@/components/CallOverlay.vue'
import LuvioLogo from '@/components/LuvioLogo.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import { useAuthStore } from '@/stores/auth'
import { useRealtimeStore } from '@/stores/realtime'

const auth = useAuthStore()
const realtime = useRealtimeStore()
const router = useRouter()

async function handleLogout() {
  realtime.disconnect()
  await auth.logout()
  router.push('/')
}

onMounted(() => {
  realtime.connect()
  realtime.refreshCounts()
})
</script>
