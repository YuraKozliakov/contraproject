import { createApp } from 'vue'
import './style.css'
import App from './App.vue'
import router from './router'


const app = createApp(App) // 1. Создаем объект приложения

app.use(router)            // 2. Подключаем роутер К ЭТОМУ объекту

app.mount('#app')          // 3. Монтируем этот объект в HTML
