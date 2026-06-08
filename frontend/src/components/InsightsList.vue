<template>
  <div class="insights-list" role="list" aria-label="Financial insights">
    <div v-if="loading" class="insights-skeleton">
      <div v-for="i in 3" :key="i" class="skeleton" style="height: 80px; border-radius: 8px"></div>
    </div>

    <div v-else-if="!insights.length" class="empty-state">
      <svg
        width="40"
        height="40"
        viewBox="0 0 24 24"
        fill="none"
        stroke="var(--gray-400)"
        stroke-width="1.5"
        aria-hidden="true"
      >
        <circle cx="12" cy="12" r="10" />
        <path d="M12 16v-4" />
        <path d="M12 8h.01" />
      </svg>
      <p>No insights yet. Add more transactions to unlock pattern analysis.</p>
    </div>

    <article
      v-else
      v-for="insight in insights"
      :key="insight.type + insight.message"
      class="insight-card"
      :class="`severity-${insight.severity}`"
      role="listitem"
    >
      <div class="insight-icon" aria-hidden="true">
        <component :is="iconForType(insight.type)" />
      </div>
      <div class="insight-body">
        <div class="insight-header">
          <span class="insight-type label">{{ labelForType(insight.type) }}</span>
          <span class="badge" :class="badgeClass(insight.severity)">{{ insight.severity }}</span>
        </div>
        <p class="insight-message">{{ insight.message }}</p>
        <div class="insight-data" v-if="parsedData(insight.supportingData)">
          <span
            v-for="(val, key) in parsedData(insight.supportingData)"
            :key="key"
            class="data-chip"
          >
            {{ formatKey(key) }}: <strong>{{ formatVal(val) }}</strong>
          </span>
        </div>
      </div>
    </article>
  </div>
</template>

<script setup lang="ts">
  import { h } from 'vue'

  defineProps<{
    insights: Array<{
      type: string
      severity: string
      message: string
      supportingData: string
    }>
    loading?: boolean
  }>()

  function iconForType(type: string) {
    const paths: Record<string, string> = {
      spend_increase: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>`,
      cashflow_risk: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>`,
      weekend_spike: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>`,
      unused_subscription: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>`,
    }
    return h('span', { innerHTML: paths[type] || paths.cashflow_risk })
  }

  function labelForType(type: string): string {
    const labels: Record<string, string> = {
      spend_increase: 'SPEND INCREASE',
      cashflow_risk: 'CASHFLOW RISK',
      weekend_spike: 'WEEKEND PATTERN',
      unused_subscription: 'RECURRING COSTS',
    }
    return labels[type] || type.replace('_', ' ').toUpperCase()
  }

  function badgeClass(severity: string): string {
    return (
      { info: 'badge-blue', warning: 'badge-yellow', danger: 'badge-red' }[severity] || 'badge-blue'
    )
  }

  function parsedData(raw: string): Record<string, unknown> | null {
    try {
      const parsed = JSON.parse(raw)
      const keep = ['delta_pct', 'projected_balance', 'ratio', 'pct_of_income', 'daily_burn']
      return Object.fromEntries(Object.entries(parsed).filter(([k]) => keep.includes(k)))
    } catch {
      return null
    }
  }

  function formatKey(key: string): string {
    return key.replace(/_/g, ' ')
  }

  function formatVal(val: unknown): string {
    if (typeof val === 'number') {
      if (Number.isInteger(val)) return val.toString()
      return val.toFixed(1)
    }
    return String(val)
  }
</script>

<style scoped>
  .insights-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .empty-state {
    text-align: center;
    padding: 48px 24px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    color: var(--gray-500);
  }

  .insight-card {
    display: flex;
    gap: 14px;
    padding: 16px 20px;
    background: white;
    border-radius: var(--radius);
    border: 1px solid var(--gray-200);
    border-left-width: 3px;
    box-shadow: var(--shadow-sm);
  }

  .severity-info {
    border-left-color: var(--slate-blue);
  }
  .severity-warning {
    border-left-color: var(--amber);
  }
  .severity-danger {
    border-left-color: var(--alert-red);
  }

  .insight-icon {
    flex-shrink: 0;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--gray-100);
    color: var(--gray-600);
  }
  .severity-danger .insight-icon {
    background: #fdecea;
    color: var(--alert-red);
  }
  .severity-warning .insight-icon {
    background: #fef6e6;
    color: var(--amber);
  }
  .severity-info .insight-icon {
    background: #e8f0fa;
    color: var(--slate-blue);
  }


  .insight-body {
    flex: 1;
    min-width: 0;
  }
  .insight-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 4px;
  }
  .insight-message {
    font-size: 14px;
    color: var(--gray-700);
    line-height: 1.5;
  }

  .insight-data {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 8px;
  }
  .data-chip {
    font-size: 11px;
    padding: 3px 8px;
    background: var(--gray-100);
    border-radius: 100px;
    color: var(--gray-600);
  }

  .insights-skeleton {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
</style>
