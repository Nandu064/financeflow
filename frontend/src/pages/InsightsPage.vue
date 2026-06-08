<template>
  <AppLayout>
    <div class="insights-page">
      <header class="page-header">
        <div>
          <h1 class="page-title">Insights</h1>
          <p class="muted">Behavioral pattern analysis — {{ currentMonthLabel }}</p>
        </div>
        <select
          v-model="selectedMonth"
          class="form-input"
          style="width: auto"
          aria-label="Select month"
        >
          <option v-for="m in monthOptions" :key="m.value" :value="m.value">{{ m.label }}</option>
        </select>
      </header>

      <!-- Health score banner -->
      <section v-if="healthScore" class="health-banner card" aria-labelledby="health-title">
        <div class="health-left">
          <div
            class="health-grade"
            :class="`grade-${healthScore.grade.toLowerCase()}`"
            aria-label="Financial health grade"
          >
            {{ healthScore.grade }}
          </div>
          <div>
            <h2 id="health-title" class="health-label">Financial Health Score</h2>
            <p class="muted">{{ healthScore.score.toFixed(0) }}/100 — {{ gradeLabel }}</p>
          </div>
        </div>
        <div class="health-metrics">
          <div class="health-metric">
            <div class="label">SAVINGS RATE</div>
            <div
              class="health-value"
              :class="healthScore.savingsRate > 0 ? 'positive' : 'negative'"
            >
              {{ healthScore.savingsRate.toFixed(1) }}%
            </div>
          </div>
          <div class="health-metric">
            <div class="label">BUDGET ADHERENCE</div>
            <div class="health-value positive">{{ healthScore.budgetAdherence.toFixed(0) }}%</div>
          </div>
          <div class="health-metric">
            <div class="label">RECURRING / INCOME</div>
            <div
              class="health-value"
              :class="healthScore.recurringRatio < 30 ? 'positive' : 'negative'"
            >
              {{ healthScore.recurringRatio.toFixed(1) }}%
            </div>
          </div>
        </div>
      </section>

      <!-- Insights by severity -->
      <div class="insights-layout">
        <div class="insights-column">
          <section
            v-if="dangerInsights.length"
            class="card insight-group"
            aria-labelledby="danger-title"
          >
            <div class="group-header">
              <h2 id="danger-title" class="section-heading">
                <span class="severity-dot danger" aria-hidden="true"></span>
                Action Required
              </h2>
              <span class="badge badge-red">{{ dangerInsights.length }}</span>
            </div>
            <InsightsList :insights="dangerInsights" />
          </section>

          <section
            v-if="warningInsights.length"
            class="card insight-group"
            aria-labelledby="warning-title"
          >
            <div class="group-header">
              <h2 id="warning-title" class="section-heading">
                <span class="severity-dot warning" aria-hidden="true"></span>
                Watch Closely
              </h2>
              <span class="badge badge-yellow">{{ warningInsights.length }}</span>
            </div>
            <InsightsList :insights="warningInsights" />
          </section>

          <section
            v-if="infoInsights.length"
            class="card insight-group"
            aria-labelledby="info-title"
          >
            <div class="group-header">
              <h2 id="info-title" class="section-heading">
                <span class="severity-dot info" aria-hidden="true"></span>
                For Your Awareness
              </h2>
              <span class="badge badge-blue">{{ infoInsights.length }}</span>
            </div>
            <InsightsList :insights="infoInsights" />
          </section>

          <div v-if="!loading && !insights.length" class="empty-card card">
            <svg
              width="48"
              height="48"
              viewBox="0 0 24 24"
              fill="none"
              stroke="var(--gray-300)"
              stroke-width="1.5"
              aria-hidden="true"
            >
              <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
            </svg>
            <h3 style="color: var(--navy)">No insights yet</h3>
            <p class="muted">
              Add at least 10 transactions across the month to unlock pattern detection.
            </p>
            <router-link to="/transactions" class="btn btn-primary">Add Transactions</router-link>
          </div>

          <div v-if="loading" class="card">
            <div class="skeleton" style="height: 80px; margin-bottom: 12px"></div>
            <div class="skeleton" style="height: 80px; margin-bottom: 12px"></div>
            <div class="skeleton" style="height: 80px"></div>
          </div>
        </div>

        <!-- Sidebar: explanation -->
        <aside class="insights-sidebar" aria-label="About insights">
          <div class="card how-card">
            <h3 class="section-heading" style="margin-bottom: 12px">How insights work</h3>
            <div class="how-item" v-for="item in howItems" :key="item.title">
              <div
                class="how-icon"
                :style="{ background: item.bg, color: item.color }"
                aria-hidden="true"
                v-html="item.icon"
              ></div>
              <div>
                <div class="how-title">{{ item.title }}</div>
                <div class="muted how-desc">{{ item.desc }}</div>
              </div>
            </div>
          </div>
        </aside>
      </div>
    </div>
  </AppLayout>
</template>

<script setup lang="ts">
  import { ref, computed } from 'vue'
  import { useQuery } from '@vue/apollo-composable'
  import AppLayout from '@/components/AppLayout.vue'
  import InsightsList from '@/components/InsightsList.vue'
  import { INSIGHTS_QUERY, HEALTH_SCORE_QUERY } from '@/graphql/queries'
  import { useMonthOptions } from '@/composables/useMonthOptions'

  const { monthOptions, currentMonthYear, monthLabel } = useMonthOptions()
  const selectedMonth = ref(currentMonthYear())
  const currentMonthLabel = computed(() => monthLabel(selectedMonth.value))

  const { result, loading } = useQuery(INSIGHTS_QUERY, () => ({ monthYear: selectedMonth.value }))
  const { result: healthResult } = useQuery(HEALTH_SCORE_QUERY, () => ({
    monthYear: selectedMonth.value,
  }))

  type Insight = { type: string; severity: string; message: string; supportingData: string }
  const insights = computed<Insight[]>(() => result.value?.insights || [])
  const healthScore = computed(() => healthResult.value?.healthScore)

  const dangerInsights = computed(() => insights.value.filter((i) => i.severity === 'danger'))
  const warningInsights = computed(() => insights.value.filter((i) => i.severity === 'warning'))
  const infoInsights = computed(() => insights.value.filter((i) => i.severity === 'info'))

  const gradeLabel = computed(() => {
    const g = healthScore.value?.grade
    return g === 'A'
      ? 'Excellent financial health'
      : g === 'B'
        ? 'Good — room to improve'
        : 'Needs attention'
  })

  const howItems = [
    {
      title: 'Spend vs Last Month',
      desc: 'Flags categories where spend increased >20% vs prior month.',
      icon: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/></svg>`,
      bg: '#e8f0fa',
      color: '#2E6DA4',
    },
    {
      title: 'Burn Rate Forecast',
      desc: 'Projects end-of-month balance based on daily spend rate.',
      icon: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>`,
      bg: '#fdecea',
      color: '#C0392B',
    },
    {
      title: 'Weekend vs Weekday',
      desc: 'Detects if weekend spending is significantly higher.',
      icon: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="3" y1="10" x2="21" y2="10"/></svg>`,
      bg: '#fef6e6',
      color: '#E8A020',
    },
    {
      title: 'Recurring Cost Sweep',
      desc: 'Shows recurring payments as a % of your monthly income.',
      icon: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/></svg>`,
      bg: '#e6f7f1',
      color: '#1A9974',
    },
  ]
</script>

<style scoped>
  .insights-page {
    display: flex;
    flex-direction: column;
    gap: 24px;
  }
  .page-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 12px;
  }
  .page-title {
    font-size: 28px;
    margin-bottom: 2px;
  }

  .health-banner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 24px;
    background: var(--navy);
    border-color: var(--navy);
  }
  .health-left {
    display: flex;
    align-items: center;
    gap: 16px;
  }
  .health-grade {
    font-size: 48px;
    font-family: var(--font-serif);
    font-weight: 600;
    line-height: 1;
  }
  .grade-a {
    color: var(--teal);
  }
  .grade-b {
    color: #7ec8e3;
  }
  .grade-c {
    color: var(--amber);
  }
  .health-label {
    color: white;
    font-size: 18px;
    margin-bottom: 2px;
  }
  .health-banner .muted {
    color: rgba(255, 255, 255, 0.5);
  }
  .health-metrics {
    display: flex;
    gap: 32px;
    flex-wrap: wrap;
  }
  .health-metric {
    text-align: center;
  }
  .health-metric .label {
    color: rgba(255, 255, 255, 0.4);
  }
  .health-value {
    font-size: 22px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
  }
  .positive {
    color: var(--teal);
  }
  .negative {
    color: #e87c7c;
  }

  .insights-layout {
    display: grid;
    grid-template-columns: 1fr 300px;
    gap: 24px;
    align-items: start;
  }
  .insights-column {
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .insight-group {
  }
  .group-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;
  }
  .section-heading {
    font-size: 16px;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .severity-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    display: inline-block;
  }
  .severity-dot.danger {
    background: var(--alert-red);
  }
  .severity-dot.warning {
    background: var(--amber);
  }
  .severity-dot.info {
    background: var(--slate-blue);
  }

  .empty-card {
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
    padding: 56px 24px;
  }

  .how-card {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .how-item {
    display: flex;
    align-items: flex-start;
    gap: 12px;
  }
  .how-icon {
    width: 32px;
    height: 32px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .how-title {
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 2px;
    color: var(--navy);
  }
  .how-desc {
    font-size: 12px;
    line-height: 1.4;
  }

  @media (max-width: 1024px) {
    .insights-layout {
      grid-template-columns: 1fr;
    }
    .insights-sidebar {
      order: -1;
    }
  }
</style>
