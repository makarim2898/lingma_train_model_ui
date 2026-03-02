import { createApp } from 'vue'
import { createPinia } from 'pinia'
import CoreUIVue from '@coreui/vue'
import App from './App.vue'
import router from './router'
import '@coreui/coreui/dist/css/coreui.min.css'

const app = createApp(App)
const pinia = createPinia()

// Use CoreUI as plugin (auto-register components & directives)
app.use(CoreUIVue)

app.use(pinia)
app.use(router)

// Global error handler
app.config.errorHandler = (err, instance, info) => {
  console.error('Global error caught:', err)
  console.error('Component instance:', instance)
  console.error('Additional info:', info)
}

// Mount the app
app.mount('#app')