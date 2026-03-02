<template>
  <AppLayout />
</template>

<script setup lang="ts">
import AppLayout from './components/AppLayout.vue'
// Root component with layout
</script>

<style>
:root {
  --cui-body-bg: #1b1b29;
  --cui-body-color: #e4e6ef;
}

body {
  background-color: var(--cui-body-bg);
  color: var(--cui-body-color);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
}

/* Dark theme overrides */
.cui-sidebar {
  background-color: #151521 !important;
}

.cui-header {
  background-color: #1b1b29 !important;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.card {
  background-color: #252538 !important;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.form-control, .form-select {
  background-color: #2d2d44 !important;
  border-color: rgba(255, 255, 255, 0.1);
  color: #e4e6ef;
}

.form-control:focus, .form-select:focus {
  background-color: #35354f !important;
  border-color: #6366f1;
  color: #e4e6ef;
  box-shadow: 0 0 0 0.2rem rgba(99, 102, 241, 0.25);
}

.btn-primary {
  background-color: #6366f1;
  border-color: #6366f1;
}

.btn-primary:hover {
  background-color: #4f46e5;
  border-color: #4f46e5;
}

.text-gradient {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
</style>
