<template>
  <router-link to="/" class="logo-link" aria-label="FinanceFlow home">
    <svg
      :width="width"
      :height="height"
      viewBox="0 0 200 48"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      role="img"
      aria-label="FinanceFlow logo"
    >
      <rect x="4" y="8" width="4" height="32" :fill="primaryColor" rx="2" />
      <rect x="4" y="8" width="16" height="4" :fill="primaryColor" rx="2" />
      <rect x="4" y="22" width="12" height="4" fill="#1A9974" rx="2" />
      <rect x="26" y="8" width="4" height="32" :fill="primaryColor" rx="2" />
      <rect x="26" y="8" width="16" height="4" :fill="primaryColor" rx="2" />
      <rect x="26" y="22" width="12" height="4" fill="#1A9974" rx="2" />
      <path
        d="M4 44 Q12 38 20 44 Q28 50 36 44 Q44 38 48 40"
        stroke="#2E6DA4"
        stroke-width="2.5"
        stroke-linecap="round"
        fill="none"
      />
      <text
        x="58"
        y="32"
        font-family="Georgia, 'Times New Roman', serif"
        font-size="22"
        font-weight="600"
        :fill="primaryColor"
        letter-spacing="-0.5"
      >
        Finance
      </text>
      <text
        x="145"
        y="32"
        font-family="Georgia, 'Times New Roman', serif"
        font-size="22"
        font-weight="600"
        fill="#1A9974"
        letter-spacing="-0.5"
      >
        Flow
      </text>
    </svg>
  </router-link>
</template>

<script setup lang="ts">
  import { computed } from 'vue'

  const props = withDefaults(
    defineProps<{
      width?: number
      height?: number
      light?: boolean
    }>(),
    {
      width: 160,
      height: 38,
      light: false,
    }
  )

  const primaryColor = computed(() => (props.light ? '#ffffff' : '#1B3A5C'))
</script>

<style scoped>
  .logo-link {
    display: inline-flex;
    align-items: center;
    text-decoration: none;
  }
</style>
