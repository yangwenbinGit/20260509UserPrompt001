import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Categories from '../views/Categories.vue'
import Stats from '../views/Stats.vue'
import Records from '../views/Records.vue'
import Login from '../views/Login.vue'
import Admin from '../views/Admin.vue'
import useAuthStore from '../store/auth'

const routes = [
  { path: '/login', name: 'Login', component: Login, meta: { title: '登录', requiresAuth: false } },
  { path: '/', name: 'Home', component: Home, meta: { title: '记一笔', requiresAuth: true } },
  { path: '/categories', name: 'Categories', component: Categories, meta: { title: '分类管理', requiresAuth: true } },
  { path: '/stats', name: 'Stats', component: Stats, meta: { title: '统计分析', requiresAuth: true } },
  { path: '/records', name: 'Records', component: Records, meta: { title: '历史记录', requiresAuth: true } },
  { path: '/admin', name: 'Admin', component: Admin, meta: { title: '管理员面板', requiresAuth: true, requiresAdmin: true } }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  document.title = `${to.meta.title} - 个人记账本`

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next({ path: '/login', query: { redirect: to.fullPath } })
  } else if (to.meta.requiresAdmin && !authStore.isAdmin) {
    next({ path: '/' })
  } else if (to.path === '/login' && authStore.isAuthenticated) {
    next({ path: '/' })
  } else {
    next()
  }
})

export default router
