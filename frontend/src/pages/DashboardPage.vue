<template>
  <AppLayout>
    <div class="dashboard">
      <header class="page-header">
        <div>
          <h1 class="page-title">Dashboard</h1>
          <p class="muted">{{ currentMonthLabel }}</p>
        </div>
        <div class="header-actions">
          <select
            v-model="selectedMonth"
            class="month-picker form-input"
            aria-label="Select month"
            style="width: auto"
          >
            <option v-for="m in monthOptions" :key="m.value" :value="m.value">{{ m.label }}</option>
          </select>
          <router-link to="/transactions?add=true" class="btn btn-primary">
            <svg
              width="14"
              height="14"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.5"
              aria-hidden="true"
            >
              <line x1="12" y1="5" x2="12" y2="19" />
              <line x1="5" y1="12" x2="19" y2="12" />
            </svg>
            Add Transaction
          </router-link>
        </div>
      </header>

      <!-- Summary cards -->
      <section class="stat-row" aria-label="Monthly summary">
        <template v-if="summaryLoading">
          <div
            v-for="i in 4"
            :key="i"
            class="skeleton"
            style="height: 110px; border-radius: 12px"
          ></div>
        </template>
        <template v-else>
          <div class="stat-card card" role="region" aria-label="Monthly income">
            <div class="label">MONTHLY INCOME</div>
            <div class="metric income-color">${{ fmt(summary?.totalIncome || 0) }}</div>
            <div class="muted">Total received</div>
          </div>
          <div class="stat-card card" role="region" aria-label="Total spent">
            <div class="label">TOTAL SPENT</div>
            <div class="metric expense-color">${{ fmt(summary?.totalExpense || 0) }}</div>
            <div class="muted">This month</div>
          </div>
          <div class="stat-card card" role="region" aria-label="Net balance">
            <div class="label">NET BALANCE</div>
            <div
              class="metric"
              :class="(summary?.net || 0) >= 0 ? 'income-color' : 'expense-color'"
            >
              {{ (summary?.net || 0) >= 0 ? '+' : '' }}${{ fmt(Math.abs(summary?.net || 0)) }}
            </div>
            <div class="muted">Income minus expenses</div>
          </div>
          <div class="stat-card card health-card" role="region" aria-label="Financial health score">
            <div class="label">HEALTH SCORE</div>
            <div class="health-grade" :class="`grade-${healthScore?.grade?.toLowerCase() || 'b'}`">
              {{ healthScore?.grade || '—' }}
            </div>
            <div class="muted">{{ gradeLabel }}</div>
          </div>
        </template>
      </section>

      <div class="dashboard-grid">
        <!-- Cashflow chart -->
        <section class="chart-section card" aria-labelledby="chart-title">
          <div class="section-header">
            <h2 id="chart-title" class="section-heading">Cashflow Forecast</h2>
            <span class="badge badge-blue">Live</span>
          </div>
          <div v-if="forecastLoading" class="skeleton" style="height: 220px"></div>
          <div v-else-if="forecast.length" class="chart-wrap">
            <Line
              :data="chartData"
              :options="chartOptions"
              aria-label="Cashflow forecast line chart"
            />
          </div>
          <div v-else class="empty-chart">
            <p class="muted">No data yet — add transactions to see your cashflow.</p>
          </div>
        </section>

        <!-- Insights -->
        <section class="insights-section" aria-labelledby="insights-title">
          <div class="section-header">
            <h2 id="insights-title" class="section-heading">Insights</h2>
            <router-link to="/insights" class="view-all">View all</router-link>
          </div>
          <InsightsList :insights="insights.slice(0, 3)" :loading="insightsLoading" />
        </section>
      </div>

      <!-- Budget overview -->
      <section class="budgets-section" aria-labelledby="budgets-title">
        <div class="section-header">
          <h2 id="budgets-title" class="section-heading">Budget Overview</h2>
          <router-link to="/budget" class="view-all">Manage budgets</router-link>
        </div>
        <div v-if="budgetsLoading" class="budget-grid">
          <div
            v-for="i in 3"
            :key="i"
            class="skeleton"
            style="height: 140px; border-radius: 12px"
          ></div>
        </div>
        <div v-else-if="budgets.length" class="budget-grid">
          <BudgetCard
            v-for="b in budgets.slice(0, 4)"
            :key="b.id"
            :budget="b"
            :days-elapsed="daysElapsed"
            :days-in-month="daysInMonth"
          />
        </div>
        <div v-else class="empty-state-sm">
          <p class="muted">
            No budgets set. <router-link to="/budget">Create your first budget →</router-link>
          </p>
        </div>
      </section>
    </div>
  </AppLayout>
</template>

<script setup lang="ts">
  import { computed, ref, watch } from 'vue'
  import { useQuery } from '@vue/apollo-composable'
  import { Line } from 'vue-chartjs'
  import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Legend,
    Filler,
  } from 'chart.js'
  import AppLayout from '@/components/AppLayout.vue'
  import InsightsList from '@/components/InsightsList.vue'
  import BudgetCard from '@/components/BudgetCard.vue'
  import {
    MONTHLY_SUMMARY_QUERY,
    INSIGHTS_QUERY,
    CASHFLOW_FORECAST_QUERY,
    BUDGETS_QUERY,
    HEALTH_SCORE_QUERY,
  } from '@/graphql/queries'
  import { useMonthOptions } from '@/composables/useMonthOptions'

  ChartJS.register(
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Legend,
    Filler
  )

  const { monthOptions, currentMonthYear, monthLabel } = useMonthOptions()
  const selectedMonth = ref(currentMonthYear())
  const currentMonthLabel = computed(() => monthLabel(selectedMonth.value))

  const today = new Date()
  const daysElapsed = today.getDate()
  const daysInMonth = new Date(today.getFullYear(), today.getMonth() + 1, 0).getDate()

  const { result: summaryResult, loading: summaryLoading } = useQuery(
    MONTHLY_SUMMARY_QUERY,
    () => ({ monthYear: selectedMonth.value })
  )
  const { result: insightsResult, loading: insightsLoading } = useQuery(INSIGHTS_QUERY, () => ({
    monthYear: selectedMonth.value,
  }))
  const { result: forecastResult, loading: forecastLoading } = useQuery(
    CASHFLOW_FORECAST_QUERY,
    () => ({ monthYear: selectedMonth.value })
  )
  const { result: budgetsResult, loading: budgetsLoading } = useQuery(BUDGETS_QUERY, () => ({
    monthYear: selectedMonth.value,
  }))
  const { result: healthResult } = useQuery(HEALTH_SCORE_QUERY, () => ({
    monthYear: selectedMonth.value,
  }), { fetchPolicy: 'cache-and-network' })

  const summary = computed(() => summaryResult.value?.monthlySummary)
  const insights = computed(() => insightsResult.value?.insights || [])
  const forecast = computed(() => forecastResult.value?.cashflowForecast || [])
  const budgets = computed(() => budgetsResult.value?.budgets || [])
  const healthScore = computed(() => healthResult.value?.healthScore)

  const gradeLabel = computed(() => {
    const g = healthScore.value?.grade
    return g === 'A'
      ? 'Excellent — on track'
      : g === 'B'
        ? 'Good — room to improve'
        : 'Needs attention'
  })

  const chartData = computed(() => {
    const actual = forecast.value.filter((p: { projected: boolean }) => !p.projected)
    const projected = forecast.value.filter((p: { projected: boolean }) => p.projected)
    const labels = forecast.value.map((p: { date: string }) => {
      const [, m, day] = p.date.split('-').map(Number)
      return day === 1 || day % 5 === 0 ? `${m}/${day}` : ''
    })
    return {
      labels,
      datasets: [
        {
          label: 'Actual',
          data: actual.map((p: { balance: number }) => p.balance),
          borderColor: '#2E6DA4',
          backgroundColor: 'rgba(46,109,164,0.06)',
          fill: true,
          tension: 0.4,
          pointRadius: 0,
          borderWidth: 2,
        },
        {
          label: 'Projected',
          data: [
            ...actual.map(() => null),
            ...projected.map((p: { balance: number }) => p.balance),
          ],
          borderColor: '#1A9974',
          borderDash: [5, 5],
          backgroundColor: 'transparent',
          tension: 0.4,
          pointRadius: 0,
          borderWidth: 2,
        },
      ],
    }
  })

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: true,
        position: 'bottom' as const,
        labels: { font: { size: 12 }, boxWidth: 14 },
      },
      tooltip: {
        callbacks: {
          label: (ctx: { parsed: { y: number } }) => `$${ctx.parsed.y.toLocaleString()}`,
        },
      },
    },
    scales: {
      x: { grid: { display: false }, ticks: { font: { size: 11 } } },
      y: {
        grid: { color: 'rgba(0,0,0,0.05)' },
        ticks: { callback: (v: unknown) => `$${Number(v).toLocaleString()}`, font: { size: 11 } },
      },
    },
  }

  function fmt(n: number) {
    return Math.abs(n).toLocaleString('en-US', {
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    })
  }
</script>

<style scoped>
  .dashboard {
    display: flex;
    flex-direction: column;
    gap: 28px;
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
  .header-actions {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .stat-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
  }
  .stat-card {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .income-color {
    color: var(--teal);
  }
  .expense-color {
    color: var(--alert-red);
  }
  .health-card {
    position: relative;
  }
  .health-grade {
    font-size: 42px;
    font-family: var(--font-serif);
    font-weight: 600;
    line-height: 1;
  }
  .grade-a {
    color: var(--teal);
  }
  .grade-b {
    color: var(--slate-blue);
  }
  .grade-c {
    color: var(--amber);
  }

  .dashboard-grid {
    display: grid;
    grid-template-columns: 1.6fr 1fr;
    gap: 20px;
    align-items: start;
  }

  .section-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;
  }
  .section-heading {
    font-size: 18px;
    margin: 0;
  }
  .view-all {
    font-size: 13px;
    color: var(--slate-blue);
    text-decoration: none;
  }
  .view-all:hover {
    text-decoration: underline;
  }

  .chart-section {
  }
  .chart-wrap {
    height: 220px;
  }
  .empty-chart {
    height: 220px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .insights-section {
  }

  .budget-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
  }

  .empty-state-sm {
    padding: 24px 0;
  }

  @media (max-width: 1024px) {
    .stat-row {
      grid-template-columns: repeat(2, 1fr);
    }
    .dashboard-grid {
      grid-template-columns: 1fr;
    }
  }
  @media (max-width: 600px) {
    .stat-row {
      grid-template-columns: repeat(2, 1fr);
    }
    .budget-grid {
      grid-template-columns: 1fr;
    }
  }
</style>
