<template>
  <AppLayout />
</template>

<script setup lang="ts">
import AppLayout from './components/AppLayout.vue'
// Root component with layout
</script>

<style>
:root {
  --cui-body-bg: #f5f7fa;
  --cui-body-color: #1f2937;
}

body {
  background: linear-gradient(135deg, #f5f7fa 0%, #e8eaf6 100%);
  color: #1f2937;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
}

/* Light modern theme */
.cui-sidebar {
  background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%) !important;
  border-right: 2px solid rgba(99, 102, 241, 0.1) !important;
}

.cui-header {
  background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%) !important;
  border-bottom: 2px solid rgba(99, 102, 241, 0.1) !important;
}

.card {
  background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%) !important;
  border: none;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
}

.form-control, .form-select {
  background-color: #ffffff !important;
  border: 2px solid rgba(99, 102, 241, 0.2);
  color: #1f2937;
}

.form-control:focus, .form-select:focus {
  background-color: #ffffff !important;
  border-color: #6366f1;
  color: #1f2937;
  box-shadow: 0 0 0 0.2rem rgba(99, 102, 241, 0.25);
}

.btn-primary {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border: none;
  box-shadow: 0 4px 8px rgba(99, 102, 241, 0.2);
}

.btn-primary:hover {
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
  box-shadow: 0 6px 12px rgba(99, 102, 241, 0.3);
}

.text-gradient {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* Card hover effects */
.card:hover {
  box-shadow: 0 8px 16px rgba(99, 102, 241, 0.15);
  transition: all 0.3s ease;
}

/* Table styling */
.table {
  --bs-table-bg: transparent;
  color: #1f2937;
}

.table-hover tbody tr:hover {
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.05) 0%, rgba(139, 92, 246, 0.05) 100%);
}

/* Alert styles */
.alert-success {
  background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
  border-color: #10b981;
  color: #065f46;
}

.alert-primary {
  background: linear-gradient(135deg, #e0e7ff 0%, #c7d2fe 100%);
  border-color: #6366f1;
  color: #3730a3;
}

.alert-info {
  background: linear-gradient(135deg, #cffafe 0%, #a5f3fc 100%);
  border-color: #06b6d1;
  color: #164e63;
}

.alert-warning {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  border-color: #f59e0b;
  color: #92400e;
}

.alert-danger {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  border-color: #ef4444;
  color: #991b1b;
}

/* Progress bar */
.progress {
  background: linear-gradient(135deg, #e0e7ff 0%, #c7d2fe 100%);
}

/* Badge styling */
.badge {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
}

.badge.bg-success {
  background: linear-gradient(135deg, #10b981 0%, #34d399 100%) !important;
}

.badge.bg-warning {
  background: linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%) !important;
}

.badge.bg-info {
  background: linear-gradient(135deg, #06b6d1 0%, #22d3ee 100%) !important;
}

.badge.bg-danger {
  background: linear-gradient(135deg, #ef4444 0%, #f87171 100%) !important;
}
</style>
