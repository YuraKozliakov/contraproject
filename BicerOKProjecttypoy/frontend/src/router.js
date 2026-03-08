import { createRouter, createWebHistory } from 'vue-router'

import main from './views/main.vue'
import Admin from './views/Admin.vue'
import User from './views/User.vue'
import SingInUser from './views/SingInUser.vue'
import userPage from './views/userPage.vue'
import adminPage from './views/adminPage.vue'

// 2. Описываем маршруты
const routes = [
  { 
    path: '/',      // Главная страница
    name: 'main',
    component: main
  },
  { 
    path: '/admin', // Страница админа
    name: 'Admin',
    component: Admin 
  },
  {
    path: '/user',
    name: '/User',
    component: User
  },
  {
    path: '/singin',
    name: 'SingInUser',
    component: SingInUser
  },
  {
    path: '/userpage',
    name: 'userPage',
    component: userPage
  },
  {
    path: '/adminpage',
    name: 'adminPage',
    component: adminPage
  }
]

// 3. Создаем объект роутера
const router = createRouter({
  history: createWebHistory(), 
  routes
})

export default router