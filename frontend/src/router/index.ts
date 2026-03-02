import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import NewTraining from '../views/NewTraining.vue'
import TrainingMonitor from '../views/TrainingMonitor.vue'
import RunHistory from '../views/RunHistory.vue'
import RunDetails from '../views/RunDetails.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'Dashboard',
      component: Dashboard
    },
    {
      path: '/new-training',
      name: 'NewTraining',
      component: NewTraining
    },
    {
      path: '/monitor/:runId',
      name: 'TrainingMonitor',
      component: TrainingMonitor
    },
    {
      path: '/history',
      name: 'RunHistory',
      component: RunHistory
    },
    {
      path: '/runs/:runId',
      name: 'RunDetails',
      component: RunDetails
    }
  ]
})

export default router
