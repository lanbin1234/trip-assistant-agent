<script setup lang="ts">
import { CompassOutlined, HistoryOutlined, HomeOutlined } from '@ant-design/icons-vue'
import { computed } from 'vue'
import { RouterLink, RouterView, useRoute } from 'vue-router'

const route = useRoute()

const navItems = [
  { to: '/', label: '开始规划', icon: HomeOutlined },
  { to: '/history', label: '历史记录', icon: HistoryOutlined },
]

const pageTitle = computed(() => {
  if (route.path.startsWith('/result')) {
    return '旅行计划'
  }
  if (route.path.startsWith('/history')) {
    return '历史记录'
  }
  return '旅游助手'
})
</script>

<template>
  <div class="layout-root">
    <header class="layout-header">
      <div class="page-shell header-inner">
        <RouterLink class="brand" to="/">
          <div class="brand-mark">
            <CompassOutlined />
          </div>
          <div>
            <div class="brand-title">旅游助手</div>
          </div>
        </RouterLink>

        <nav class="nav-bar glass-card">
          <RouterLink
            v-for="item in navItems"
            :key="item.to"
            :to="item.to"
            class="nav-link"
            :class="{ active: route.path === item.to }"
          >
            <component :is="item.icon" />
            <span>{{ item.label }}</span>
          </RouterLink>
        </nav>
      </div>
    </header>

    <main class="layout-main">
      <div class="page-shell">
        <div class="page-banner">
          <div class="page-title">{{ pageTitle }}</div>
        </div>
        <RouterView />
      </div>
    </main>
  </div>
</template>

<style scoped>
.layout-root {
  min-height: 100vh;
}

.layout-header {
  position: sticky;
  top: 0;
  z-index: 10;
  padding: 18px 0 10px;
  background: linear-gradient(180deg, rgba(246, 251, 250, 0.9), rgba(246, 251, 250, 0.5), transparent);
  backdrop-filter: blur(10px);
}

.header-inner {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: center;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 14px;
  color: var(--text-main);
}

.brand-mark {
  display: grid;
  place-items: center;
  width: 52px;
  height: 52px;
  border-radius: 18px;
  background: linear-gradient(145deg, var(--brand), #0c4e63);
  color: #fff;
  font-size: 24px;
  box-shadow: 0 14px 28px rgba(15, 118, 110, 0.25);
}

.brand-title {
  font-size: 22px;
  font-weight: 700;
}

.nav-bar {
  display: inline-flex;
  gap: 8px;
  padding: 8px;
  border-radius: 20px;
}

.nav-link {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 14px;
  border-radius: 14px;
  color: var(--text-subtle);
  transition: all 0.2s ease;
}

.nav-link.active,
.nav-link:hover {
  background: var(--brand-soft);
  color: var(--brand);
}

.layout-main {
  padding: 12px 0 40px;
}

.page-banner {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 24px;
}

.page-title {
  font-size: 30px;
  font-weight: 700;
  letter-spacing: -0.02em;
}

@media (max-width: 960px) {
  .header-inner {
    flex-direction: column;
    align-items: stretch;
  }

  .nav-bar {
    width: 100%;
    justify-content: center;
  }
}
</style>
