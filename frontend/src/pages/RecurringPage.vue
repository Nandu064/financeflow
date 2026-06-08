<template>
  <AppLayout>
    <div class="recurring-page">
      <header class="page-header">
        <div>
          <h1 class="page-title">Recurring Payments</h1>
          <p class="muted">Track subscriptions and regular expenses — your payment radar</p>
        </div>
        <button class="btn btn-primary" @click="showForm = !showForm">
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
          Add Recurring
        </button>
      </header>

      <!-- Summary stats -->
      <section class="stats-row" aria-label="Recurring payment summary">
        <div class="stat-card card">
          <div class="label">MONTHLY TOTAL</div>
          <div class="metric">${{ fmt(monthlyTotal) }}</div>
          <div class="muted">{{ payments.length }} active payments</div>
        </div>
        <div class="stat-card card">
          <div class="label">WEEKLY AVERAGE</div>
          <div class="metric">${{ fmt(monthlyTotal / 4.33) }}</div>
          <div class="muted">Per week on average</div>
        </div>
        <div class="stat-card card">
          <div class="label">ANNUAL COST</div>
          <div class="metric">${{ fmt(monthlyTotal * 12) }}</div>
          <div class="muted">Projected yearly total</div>
        </div>
      </section>

      <!-- Add form -->
      <Transition name="slide">
        <section v-if="showForm" class="card form-section" aria-labelledby="recurring-form-title">
          <h2 id="recurring-form-title" class="section-heading" style="margin-bottom: 16px">
            Add Recurring Payment
          </h2>
          <form class="recurring-form" @submit.prevent="addPayment" novalidate>
            <div class="form-row">
              <div class="form-group">
                <label class="form-label" for="r-name"
                  >Name <span style="color: var(--alert-red)">*</span></label
                >
                <input
                  id="r-name"
                  v-model="form.name"
                  type="text"
                  class="form-input"
                  placeholder="Netflix, Gym, Rent..."
                  required
                  :aria-invalid="!!errors.name"
                />
                <span v-if="errors.name" class="form-error" role="alert">{{ errors.name }}</span>
              </div>
              <div class="form-group">
                <label class="form-label" for="r-amount"
                  >Amount <span style="color: var(--alert-red)">*</span></label
                >
                <div class="input-prefix">
                  <span class="prefix" aria-hidden="true">$</span>
                  <input
                    id="r-amount"
                    v-model.number="form.amount"
                    type="number"
                    min="0.01"
                    step="0.01"
                    class="form-input with-prefix"
                    placeholder="15.99"
                    required
                    :aria-invalid="!!errors.amount"
                  />
                </div>
                <span v-if="errors.amount" class="form-error" role="alert">{{
                  errors.amount
                }}</span>
              </div>
            </div>
            <div class="form-row">
              <div class="form-group">
                <label class="form-label" for="r-schedule"
                  >Schedule <span style="color: var(--alert-red)">*</span></label
                >
                <select id="r-schedule" v-model="form.schedule" class="form-input">
                  <option value="monthly">Monthly</option>
                  <option value="weekly">Weekly</option>
                  <option value="yearly">Yearly</option>
                </select>
              </div>
              <div class="form-group">
                <label class="form-label" for="r-next"
                  >Next Date <span style="color: var(--alert-red)">*</span></label
                >
                <input
                  id="r-next"
                  v-model="form.nextDate"
                  type="date"
                  class="form-input"
                  required
                />
              </div>
              <div class="form-group">
                <label class="form-label" for="r-cat">Category</label>
                <select id="r-cat" v-model="form.categoryId" class="form-input">
                  <option value="">No category</option>
                  <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
                </select>
              </div>
            </div>
            <div class="form-actions">
              <button type="button" class="btn btn-outline" @click="showForm = false">
                Cancel
              </button>
              <button type="submit" class="btn btn-primary" :disabled="addLoading">
                {{ addLoading ? 'Adding...' : 'Add Payment' }}
              </button>
            </div>
          </form>
        </section>
      </Transition>

      <!-- Weekly calendar -->
      <section class="card calendar-section" aria-labelledby="calendar-title">
        <h2 id="calendar-title" class="section-heading" style="margin-bottom: 20px">
          Subscription Calendar
        </h2>
        <div v-if="loading" class="skeleton" style="height: 200px"></div>
        <div v-else-if="!payments.length" class="empty-state">
          <p class="muted">
            No recurring payments tracked yet. Add your subscriptions to see the calendar.
          </p>
        </div>
        <div v-else class="week-groups">
          <div v-for="weekLabel in ALL_WEEKS" :key="weekLabel" class="week-group">
            <div class="week-header">
              <span class="week-label label">{{ weekLabel }}</span>
              <span class="week-total"
                >${{
                  fmt(
                    (groupedByWeek[weekLabel] || []).reduce(
                      (s: number, p: { amount: number }) => s + p.amount,
                      0
                    )
                  )
                }}</span
              >
            </div>
            <div class="week-payments">
              <div
                v-if="!groupedByWeek[weekLabel]?.length"
                class="muted"
                style="padding: 10px 10px; font-size: 13px"
              >
                No subscriptions this week
              </div>
              <div
                v-for="p in groupedByWeek[weekLabel] || []"
                :key="p.id + p.nextDate"
                class="payment-row"
              >
                <div class="payment-info">
                  <span
                    v-if="p.category"
                    class="cat-dot"
                    :style="{ background: p.category.color }"
                    aria-hidden="true"
                  ></span>
                  <div>
                    <div class="payment-name">{{ p.name }}</div>
                    <div class="muted">{{ formatDate(p.nextDate) }} · {{ p.schedule }}</div>
                  </div>
                </div>
                <div class="payment-right">
                  <span class="payment-amount">${{ fmt(p.amount) }}</span>
                  <button
                    class="delete-btn"
                    @click="deletePayment(p.id, p.name, p.nextDate)"
                    :disabled="isPast(p.nextDate)"
                    :title="
                      isPast(p.nextDate)
                        ? 'Already paid — cannot remove a past payment'
                        : 'Remove subscription'
                    "
                    :aria-label="`Delete ${p.name} recurring payment`"
                  >
                    <svg
                      width="14"
                      height="14"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                      aria-hidden="true"
                    >
                      <polyline points="3 6 5 6 21 6" />
                      <path
                        d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"
                      />
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  </AppLayout>
</template>

<script setup lang="ts">
  import { ref, computed, reactive } from 'vue'
  import { useQuery, useMutation } from '@vue/apollo-composable'
  import AppLayout from '@/components/AppLayout.vue'
  import { RECURRING_PAYMENTS_QUERY, CATEGORIES_QUERY } from '@/graphql/queries'
  import {
    ADD_RECURRING_PAYMENT_MUTATION,
    DELETE_RECURRING_PAYMENT_MUTATION,
  } from '@/graphql/mutations'
  import { useAlert } from '@/composables/useAlert'

  const { confirm, success, error } = useAlert()
  const showForm = ref(false)

  const ALL_WEEKS = [
    'Week 1 (day 1–7)',
    'Week 2 (day 8–14)',
    'Week 3 (day 15–21)',
    'Week 4 (day 22–31)',
  ]

  function isPast(dateStr: string): boolean {
    const [y, m, d] = dateStr.split('-').map(Number)
    const payDate = new Date(y, m - 1, d)
    const todayDate = new Date()
    todayDate.setHours(0, 0, 0, 0)
    return payDate < todayDate
  }

  const today = (() => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}` })()
  const form = reactive({
    name: '',
    amount: null as number | null,
    schedule: 'monthly',
    nextDate: today,
    categoryId: '',
  })
  const errors = reactive({ name: '', amount: '' })

  const { result, loading, refetch } = useQuery(RECURRING_PAYMENTS_QUERY)
  const { result: catsResult } = useQuery(CATEGORIES_QUERY)
  const { mutate: addMutate, loading: addLoading } = useMutation(ADD_RECURRING_PAYMENT_MUTATION)
  const { mutate: deleteMutate } = useMutation(DELETE_RECURRING_PAYMENT_MUTATION)

  type Payment = {
    id: string
    name: string
    amount: number
    schedule: string
    nextDate: string
    category?: { id: string; name: string; color: string; icon: string }
  }
  const payments = computed<Payment[]>(() => result.value?.recurringPayments || [])
  const categories = computed(() => catsResult.value?.categories || [])

  const monthlyTotal = computed(() =>
    payments.value.reduce((s, p) => {
      if (p.schedule === 'monthly') return s + p.amount
      if (p.schedule === 'weekly') return s + p.amount * 4.33
      if (p.schedule === 'yearly') return s + p.amount / 12
      return s
    }, 0)
  )

  function getWeekLabel(day: number): string {
    if (day <= 7) return 'Week 1 (day 1–7)'
    if (day <= 14) return 'Week 2 (day 8–14)'
    if (day <= 21) return 'Week 3 (day 15–21)'
    return 'Week 4 (day 22–31)'
  }

  const groupedByWeek = computed(() => {
    const groups: Record<string, Payment[]> = {}

    // Parse date string without timezone conversion (treat as local date)
    function parseDay(dateStr: string): number {
      const parts = dateStr.split('-')
      return parseInt(parts[2], 10)
    }

    const sorted = [...payments.value].sort((a, b) => parseDay(a.nextDate) - parseDay(b.nextDate))

    for (const p of sorted) {
      const startDay = parseDay(p.nextDate)

      if (p.schedule === 'weekly') {
        // Place the payment in every week it falls in for the current month
        let day = startDay
        while (day <= 31) {
          const week = getWeekLabel(day)
          if (!groups[week]) groups[week] = []
          const adjustedDate = p.nextDate.slice(0, 8) + String(day).padStart(2, '0')
          groups[week].push({ ...p, nextDate: adjustedDate })
          day += 7
        }
      } else {
        const week = getWeekLabel(startDay)
        if (!groups[week]) groups[week] = []
        groups[week].push(p)
      }
    }

    // Sort each week's payments by day so weekly duplicates land in the right position
    for (const week in groups) {
      groups[week].sort((a, b) => parseDay(a.nextDate) - parseDay(b.nextDate))
    }

    return groups
  })

  function validate(): boolean {
    errors.name = ''
    errors.amount = ''
    if (!form.name.trim()) {
      errors.name = 'Name is required'
      return false
    }
    if (!form.amount || form.amount <= 0) {
      errors.amount = 'Enter a valid amount'
      return false
    }
    return true
  }

  async function addPayment() {
    if (!validate()) return
    try {
      await addMutate({
        name: form.name,
        amount: form.amount,
        schedule: form.schedule,
        nextDate: form.nextDate,
        categoryId: form.categoryId || null,
      })
      showForm.value = false
      Object.assign(form, {
        name: '',
        amount: null,
        schedule: 'monthly',
        nextDate: today,
        categoryId: '',
      })
      refetch()
      success('Recurring payment added')
    } catch {
      error('Failed to add payment')
    }
  }

  const removeReasons = [
    'Cancelled subscription',
    'Switched to a different plan',
    'One-time charge, not recurring',
    'Added by mistake / duplicate',
    'Other',
  ]
  const selectedReason = ref('')

  async function deletePayment(id: string, name: string, nextDate: string) {
    if (isPast(nextDate)) return // Guard: already paid, cannot delete

    selectedReason.value = ''
    const reason = await new Promise<string | null>((resolve) => {
      const el = document.createElement('div')
      el.innerHTML = `
        <p style="margin-bottom:12px;color:#6b7280;font-size:14px;">
          Why are you removing <strong>${name}</strong>?
        </p>
        <select id="remove-reason-select" style="width:100%;padding:8px;border:1px solid #d1d5db;border-radius:6px;font-size:14px;">
          <option value="">Select a reason…</option>
          ${removeReasons.map((r) => `<option value="${r}">${r}</option>`).join('')}
        </select>
      `
      const dialog = document.createElement('dialog')
      dialog.style.cssText =
        'padding:24px;border-radius:12px;border:none;box-shadow:0 8px 32px rgba(0,0,0,.15);width:360px;max-width:90vw;'
      const title = document.createElement('h3')
      title.textContent = 'Remove recurring payment'
      title.style.cssText = 'margin:0 0 16px;font-size:17px;color:#1a2744;'
      const actions = document.createElement('div')
      actions.style.cssText = 'display:flex;gap:8px;justify-content:flex-end;margin-top:20px;'
      const cancelBtn = document.createElement('button')
      cancelBtn.textContent = 'Cancel'
      cancelBtn.style.cssText =
        'padding:8px 16px;border:1px solid #d1d5db;border-radius:6px;background:white;cursor:pointer;font-size:14px;'
      const confirmBtn = document.createElement('button')
      confirmBtn.textContent = 'Remove'
      confirmBtn.style.cssText =
        'padding:8px 16px;border:none;border-radius:6px;background:#dc2626;color:white;cursor:pointer;font-size:14px;'
      actions.append(cancelBtn, confirmBtn)
      dialog.append(title, el, actions)
      document.body.appendChild(dialog)
      dialog.showModal()
      cancelBtn.onclick = () => {
        dialog.close()
        document.body.removeChild(dialog)
        resolve(null)
      }
      confirmBtn.onclick = () => {
        const sel = document.getElementById('remove-reason-select') as HTMLSelectElement
        const val = sel?.value || 'Other'
        dialog.close()
        document.body.removeChild(dialog)
        resolve(val)
      }
    })

    if (!reason) return
    try {
      await deleteMutate({ id })
      refetch()
      success(`Removed "${name}" — ${reason}`)
    } catch {
      error('Failed to remove')
    }
  }
  function fmt(n: number) {
    return Math.abs(n).toLocaleString('en-US', {
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    })
  }
  function formatDate(d: string) {
    // Parse as local date to avoid UTC-to-local timezone shift (e.g. Jun 13 → Jun 12)
    const [year, month, day] = d.split('-').map(Number)
    const local = new Date(year, month - 1, day)
    return local.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  }
</script>

<style scoped>
  .recurring-page {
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
  .stats-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
  }
  .stat-card {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .section-heading {
    font-size: 18px;
  }
  .form-section {
  }
  .recurring-form {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .form-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
  }
  .form-actions {
    display: flex;
    gap: 10px;
    justify-content: flex-end;
  }
  .input-prefix {
    position: relative;
  }
  .prefix {
    position: absolute;
    left: 12px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--gray-500);
    pointer-events: none;
  }
  .with-prefix {
    padding-left: 28px;
  }
  .calendar-section {
  }
  .empty-state {
    padding: 32px 0;
    text-align: center;
  }
  .week-groups {
    display: flex;
    flex-direction: column;
    gap: 20px;
  }
  .week-group {
    border: 1px solid var(--gray-200);
    border-radius: var(--radius);
    overflow: hidden;
  }
  .week-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 16px;
    background: var(--gray-100);
  }
  .week-label {
    color: var(--navy);
  }
  .week-total {
    font-weight: 600;
    font-size: 14px;
    color: var(--navy);
  }
  .week-payments {
    display: flex;
    flex-direction: column;
  }
  .payment-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    border-bottom: 1px solid var(--gray-100);
  }
  .payment-row:last-child {
    border-bottom: none;
  }
  .payment-info {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .cat-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex-shrink: 0;
  }
  .payment-name {
    font-size: 14px;
    font-weight: 500;
  }
  .payment-right {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .payment-amount {
    font-weight: 600;
    font-size: 14px;
    font-variant-numeric: tabular-nums;
  }
  .delete-btn {
    background: none;
    border: none;
    color: var(--gray-400);
    cursor: pointer;
    padding: 6px;
    border-radius: 4px;
    display: flex;
    min-width: 32px;
    min-height: 32px;
    align-items: center;
    justify-content: center;
    transition:
      color var(--transition),
      background var(--transition);
  }
  .delete-btn:hover {
    color: var(--alert-red);
    background: #fdecea;
  }
  .delete-btn:disabled {
    opacity: 0.3;
    cursor: not-allowed;
  }
  .delete-btn:disabled:hover {
    color: var(--gray-400);
    background: none;
  }
  .slide-enter-active,
  .slide-leave-active {
    transition: all 0.2s ease;
  }
  .slide-enter-from,
  .slide-leave-to {
    opacity: 0;
    transform: translateY(-8px);
  }
  .fade-enter-active,
  .fade-leave-active {
    transition: opacity 0.2s;
  }
  .fade-enter-from,
  .fade-leave-to {
    opacity: 0;
  }
  @media (max-width: 768px) {
    .stats-row {
      grid-template-columns: 1fr;
    }
    .form-row {
      grid-template-columns: 1fr;
    }
  }
</style>
