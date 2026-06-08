<template>
  <div
    class="budget-card card"
    :class="`status-${budget.status}`"
    role="region"
    :aria-label="`${budget.category.name} budget`"
  >
    <div class="budget-header">
      <div class="category-tag">
        <span
          class="category-dot"
          :style="{ background: budget.category.color }"
          aria-hidden="true"
        ></span>
        <span class="category-name">{{ budget.category.name }}</span>
      </div>
      <span
        class="badge"
        :class="`badge-${budget.status === 'green' ? 'green' : budget.status === 'yellow' ? 'yellow' : 'red'}`"
      >
        {{ statusLabel }}
      </span>
    </div>

    <div class="budget-amounts">
      <div>
        <div class="label">SPENT</div>
        <div class="metric" :class="spentColor">${{ fmt(budget.spent) }}</div>
      </div>
      <div class="budget-divider" aria-hidden="true"></div>
      <div>
        <div class="label">LIMIT</div>
        <div class="metric">${{ fmt(budget.monthlyLimit) }}</div>
      </div>
      <div>
        <div class="label" :class="{ 'label-danger': remaining < 0 }">
          {{ remaining < 0 ? 'OVER BY' : 'REMAINING' }}
        </div>
        <div class="metric" :class="remainingColor">${{ fmt(remaining) }}</div>
      </div>
    </div>

    <div
      class="progress-bar"
      role="progressbar"
      :aria-valuenow="pct"
      aria-valuemin="0"
      aria-valuemax="100"
      :aria-label="`${pct.toFixed(0)}% of budget used`"
    >
      <div
        class="progress-fill"
        :class="budget.status"
        :style="{ width: `${Math.min(pct, 100)}%` }"
      ></div>
    </div>

    <div class="budget-footer">
      <span class="muted">{{ pct.toFixed(0) }}% used</span>
      <span class="muted" v-if="budget.status === 'yellow'">Approaching limit</span>
      <span class="muted" v-if="budget.status === 'red'" style="color: var(--alert-red)"
        >Over budget</span
      >
    </div>

    <div v-if="projected" class="projected-warning">
      <svg
        width="14"
        height="14"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        aria-hidden="true"
      >
        <path
          d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"
        />
        <line x1="12" y1="9" x2="12" y2="13" />
        <line x1="12" y1="17" x2="12.01" y2="17" />
      </svg>
      At this pace, you'll reach ${{ fmt(projected) }} by month-end
    </div>
  </div>
</template>

<script setup lang="ts">
  import { computed } from 'vue'

  const props = defineProps<{
    budget: {
      id: string
      category: { id: string; name: string; color: string; icon: string }
      monthlyLimit: number
      spent: number
      status: 'green' | 'yellow' | 'red'
      monthYear: string
    }
    daysElapsed?: number
    daysInMonth?: number
  }>()

  const pct = computed(() =>
    props.budget.monthlyLimit > 0 ? (props.budget.spent / props.budget.monthlyLimit) * 100 : 0
  )
  const remaining = computed(() => props.budget.monthlyLimit - props.budget.spent)

  const projected = computed(() => {
    if (!props.daysElapsed || !props.daysInMonth || props.daysElapsed === 0) return null
    const daily = props.budget.spent / props.daysElapsed
    const proj = daily * props.daysInMonth
    return proj > props.budget.monthlyLimit ? proj : null
  })

  const statusLabel = computed(
    () => ({ green: 'On Track', yellow: 'Caution', red: 'Over Budget' })[props.budget.status]
  )
  const spentColor = computed(() => (props.budget.status === 'red' ? 'text-danger' : ''))
  const remainingColor = computed(() => (remaining.value < 0 ? 'text-danger' : ''))

  function fmt(n: number) {
    return Math.abs(n).toLocaleString('en-US', {
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    })
  }
</script>

<style scoped>
  .budget-card {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .budget-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .category-tag {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .category-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    flex-shrink: 0;
  }
  .category-name {
    font-weight: 500;
    font-size: 15px;
  }

  .budget-amounts {
    display: flex;
    gap: 0;
    align-items: center;
  }
  .budget-amounts > div:not(.budget-divider) {
    flex: 1;
  }
  .budget-divider {
    width: 1px;
    height: 40px;
    background: var(--gray-200);
    margin: 0 12px;
  }

  .metric {
    font-size: 22px;
  }
  .text-danger {
    color: var(--alert-red);
  }
  .label-danger {
    color: var(--alert-red);
    font-weight: 600;
  }

  .budget-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .projected-warning {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: var(--amber);
    background: #fef6e6;
    padding: 8px 12px;
    border-radius: var(--radius-sm);
    margin-top: -4px;
  }

  .status-red {
    border-left: 3px solid var(--alert-red);
  }
  .status-yellow {
    border-left: 3px solid var(--amber);
  }
  .status-green {
    border-left: 3px solid var(--teal);
  }
</style>
