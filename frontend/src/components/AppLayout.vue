<template>
  <div class="wrapper d-flex flex-column min-vh-100">
    <CHeader position="sticky" className="mb-4">
      <CContainer fluid class="border-bottom px-4">
        <div class="d-flex align-items-center">
          <router-link to="/" class="navbar-brand">
            <span class="fs-4 fw-bold text-gradient">🎯 YOLO Training Studio</span>
          </router-link>
          
          <CNav class="ms-auto">
            <CNavItem>
              <router-link to="/" class="nav-link">
                Dashboard
              </router-link>
            </CNavItem>
            
            <CNavItem>
              <router-link to="/new-training" class="nav-link">
                New Training
              </router-link>
            </CNavItem>
            
            <CNavItem>
              <router-link to="/history" class="nav-link">
                History
              </router-link>
            </CNavItem>
          </CNav>
          
          <div class="ms-3">
            <CBadge v-if="trainingStore.isTrainingActive" color="primary" class="px-3 py-2">
              <span class="dot me-2"></span>
              Training Active
            </CBadge>
          </div>
        </div>
      </CContainer>
    </CHeader>

    <div class="body flex-grow-1 px-4">
      <CContainer lg="xxl" fluid>
        <router-view />
      </CContainer>
    </div>

    <CFooter className="mt-auto border-top py-3">
      <CContainer fluid>
        <div class="text-medium-emphasis small text-center">
          © 2024 YOLO Training Studio • Powered by Ultralytics YOLOv8
        </div>
      </CContainer>
    </CFooter>
  </div>
</template>

<script setup lang="ts">
import { useTrainingStore } from '../stores/trainingStore'

const trainingStore = useTrainingStore()
</script>

<style scoped>
.text-gradient {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: currentColor;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.navbar-brand {
  text-decoration: none;
  transition: opacity 0.2s;
}

.navbar-brand:hover {
  opacity: 0.8;
}

.header-nav {
  display: flex;
  align-items: center;
}

.cheader {
  background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%) !important;
  border-bottom: 2px solid rgba(99, 102, 241, 0.1) !important;
}

.cbody {
  background: linear-gradient(135deg, #f5f7fa 0%, #e8eaf6 100%);
}

.cfooter {
  background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%) !important;
}

.badge {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
}
</style>
