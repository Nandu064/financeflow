<template>
  <AppLayout :no-scroll="!isMobile">
    <div class="transactions-page">
      <header class="page-header">
        <div>
          <h1 class="page-title">Transactions</h1>
          <p class="muted">{{ monthLabel(selectedMonth) }}</p>
        </div>
        <div class="header-actions">
          <select
            v-model="selectedMonth"
            class="form-input"
            style="width: auto"
            aria-label="Select month"
          >
            <option v-for="m in monthOptions" :key="m.value" :value="m.value">{{ m.label }}</option>
          </select>
          <button class="btn btn-primary" @click="showForm = true">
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
          </button>
        </div>
      </header>

      <!-- Add Transaction Modal -->
      <Teleport to="body">
        <Transition name="modal-fade">
          <div v-if="showForm" class="modal-overlay" @click.self="showForm = false" role="dialog" aria-modal="true" aria-labelledby="modal-form-title">
            <div class="modal-card">
              <div class="modal-header">
                <h2 id="modal-form-title">New Transaction</h2>
                <button class="modal-close" @click="showForm = false" aria-label="Close">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                    <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
                  </svg>
                </button>
              </div>
              <TransactionForm
                :categories="categories"
                :loading="addLoading"
                @submit="addTransaction"
                @cancel="showForm = false"
              />
            </div>
          </div>
        </Transition>
      </Teleport>

      <!-- Filters -->
      <div class="filters card" role="search">
        <input
          v-model="search"
          type="search"
          class="form-input search-input"
          placeholder="Search by notes or category…"
          aria-label="Search transactions"
        />
        <select v-model="filterType" class="form-input filter-select" aria-label="Filter by type">
          <option value="">All types</option>
          <option value="expense">Expenses</option>
          <option value="income">Income</option>
        </select>
        <select
          v-model="filterCategory"
          class="form-input filter-select"
          aria-label="Filter by category"
        >
          <option value="">All categories</option>
          <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
        </select>
        <select
          v-model="filterRecurring"
          class="form-input filter-select"
          aria-label="Filter by recurring"
        >
          <option value="">All transactions</option>
          <option value="true">Recurring only</option>
          <option value="false">Non-recurring only</option>
        </select>
      </div>

      <!-- Totals bar -->
      <div class="totals-bar card">
        <div class="total-item">
          <span class="label">TRANSACTIONS</span>
          <span class="total-num">{{ filteredTransactions.length }}</span>
        </div>
        <div class="total-divider" aria-hidden="true"></div>
        <div class="total-item">
          <span class="label">INCOME</span>
          <span class="total-num income-color">+${{ fmt(totalIncome) }}</span>
        </div>
        <div class="total-divider" aria-hidden="true"></div>
        <div class="total-item">
          <span class="label">EXPENSES</span>
          <span class="total-num expense-color">−${{ fmt(totalExpense) }}</span>
        </div>
        <div class="total-divider" aria-hidden="true"></div>
        <div class="total-item">
          <span class="label">NET</span>
          <span
            class="total-num"
            :class="totalIncome - totalExpense >= 0 ? 'income-color' : 'expense-color'"
          >
            {{ totalIncome - totalExpense >= 0 ? '+' : '−' }}${{
              fmt(Math.abs(totalIncome - totalExpense))
            }}
          </span>
        </div>
      </div>

      <!-- Virtualized table -->
      <section class="card table-section" aria-labelledby="txn-table-title">
        <h2 id="txn-table-title" class="sr-only">Transactions list</h2>

        <div v-if="loading" class="skeleton-list">
          <div
            v-for="i in 8"
            :key="i"
            class="skeleton"
            style="height: 52px; border-radius: 4px"
          ></div>
        </div>

        <div v-else-if="!filteredTransactions.length" class="empty-state">
          <svg
            width="40"
            height="40"
            viewBox="0 0 24 24"
            fill="none"
            stroke="var(--gray-300)"
            stroke-width="1.5"
            aria-hidden="true"
          >
            <line x1="12" y1="1" x2="12" y2="23" />
            <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" />
          </svg>
          <p>No transactions found.</p>
          <button class="btn btn-primary" @click="showForm = true">Add one now</button>
        </div>

        <template v-else>
          <!-- Table header — sticky -->
          <div class="txn-thead" role="row">
            <div class="th" role="columnheader">Date</div>
            <div class="th" role="columnheader">Category</div>
            <div class="th th-notes" role="columnheader">Notes</div>
            <div class="th th-method" role="columnheader">Method</div>
            <div class="th th-amount" role="columnheader">Amount</div>
            <div class="th th-action" role="columnheader"><span class="sr-only">Actions</span></div>
          </div>

          <!-- Mobile: plain list, no virtualisation -->
          <div v-if="isMobile" class="mobile-list" role="table" aria-label="Transactions">
            <div
              v-for="txn in filteredTransactions"
              :key="txn.id"
              class="txn-row"
              :class="txn.type"
              role="row"
            >
              <template v-if="txn as Txn">
                <div class="td td-date">{{ formatDate(txn.date) }}</div>
                <div class="td td-cat">
                  <span v-if="txn.category" class="cat-tag">
                    <span class="cat-dot-sm" :style="{ background: txn.category.color }"></span>
                    {{ txn.category.name }}
                  </span>
                </div>
                <div class="td td-amount" :class="txn.type === 'income' ? 'income' : 'expense'">
                  {{ txn.type === 'income' ? '+' : '-' }}${{ fmt(txn.amount) }}
                </div>
                <div class="td td-action">
                  <button class="void-btn" @click="voidTransaction(txn.id)" :aria-label="`Remove transaction`">×</button>
                </div>
              </template>
            </div>
          </div>

          <!-- Desktop: virtual scroll container — fills remaining height -->
          <div v-else ref="scrollEl" class="virtual-scroll" role="table" aria-label="Transactions">
            <div :style="{ height: `${totalSize}px`, position: 'relative' }">
              <div
                v-for="vRow in virtualRows"
                :key="vRow.index"
                class="txn-row"
                :class="filteredTransactions[vRow.index]?.type"
                role="row"
                :style="{ position: 'absolute', top: `${vRow.start}px`, width: '100%' }"
              >
                <template v-if="filteredTransactions[vRow.index] as Txn">
                  <div class="td td-date muted">
                    {{ formatDate(filteredTransactions[vRow.index].date) }}
                  </div>
                  <div class="td">
                    <span v-if="filteredTransactions[vRow.index].category" class="cat-tag">
                      <span
                        class="cat-dot"
                        :style="{ background: filteredTransactions[vRow.index].category!.color }"
                        aria-hidden="true"
                      ></span>
                      {{ filteredTransactions[vRow.index].category!.name }}
                    </span>
                    <span v-else class="muted">—</span>
                  </div>
                  <div class="td td-notes">{{ filteredTransactions[vRow.index].notes || '—' }}</div>
                  <div class="td td-method muted">
                    {{ filteredTransactions[vRow.index].paymentMethod || '—' }}
                  </div>
                  <div
                    class="td td-amount"
                    :class="
                      filteredTransactions[vRow.index].type === 'income'
                        ? 'income-color'
                        : 'expense-color'
                    "
                  >
                    {{ filteredTransactions[vRow.index].type === 'income' ? '+' : '−' }}${{
                      fmt(filteredTransactions[vRow.index].amount)
                    }}
                  </div>
                  <div class="td td-action">
                    <button
                      class="void-btn"
                      @click="voidTransaction(filteredTransactions[vRow.index].id)"
                      :aria-label="`Void $${fmt(filteredTransactions[vRow.index].amount)} transaction`"
                      title="Void transaction"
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
                        <line x1="18" y1="6" x2="6" y2="18" />
                        <line x1="6" y1="6" x2="18" y2="18" />
                      </svg>
                    </button>
                  </div>
                </template>
              </div>
            </div>
          </div>
        </template>
      </section>
    </div>
  </AppLayout>
</template>

<script setup lang="ts">
  import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
  import { useQuery, useMutation } from '@vue/apollo-composable'
  import { useVirtualizer } from '@tanstack/vue-virtual'
  import { useRoute } from 'vue-router'
  import AppLayout from '@/components/AppLayout.vue'
  import TransactionForm from '@/components/TransactionForm.vue'
  import { TRANSACTIONS_QUERY, CATEGORIES_QUERY } from '@/graphql/queries'
  import { ADD_TRANSACTION_MUTATION, VOID_TRANSACTION_MUTATION } from '@/graphql/mutations'
  import { useAlert } from '@/composables/useAlert'
  import { useMonthOptions } from '@/composables/useMonthOptions'

  const { confirm, success, error } = useAlert()
  const { monthOptions, currentMonthYear, monthLabel } = useMonthOptions()

  const isMobile = ref(window.innerWidth <= 768)
  const onResize = () => { isMobile.value = window.innerWidth <= 768 }
  onMounted(() => window.addEventListener('resize', onResize))
  onUnmounted(() => window.removeEventListener('resize', onResize))

  const ROW_H = 52

  const route = useRoute()
  const selectedMonth = ref(currentMonthYear())
  const showForm = ref(false)

  onMounted(() => {
    if (route.query.add === 'true') showForm.value = true
  })
  const search = ref('')
  const filterType = ref('')
  const filterCategory = ref('')
  const filterRecurring = ref('')

  const { result, loading, refetch } = useQuery(TRANSACTIONS_QUERY, () => ({
    monthYear: selectedMonth.value,
    limit: 500,
    isRecurring: filterRecurring.value === '' ? undefined : filterRecurring.value === 'true',
  }))
  const { result: catsResult } = useQuery(CATEGORIES_QUERY)
  const { mutate: addMutate, loading: addLoading } = useMutation(ADD_TRANSACTION_MUTATION)
  const { mutate: voidMutate } = useMutation(VOID_TRANSACTION_MUTATION)

  type Txn = {
    id: string
    amount: number
    date: string
    type: string
    paymentMethod?: string
    notes?: string
    isVoid: boolean
    isRecurring: boolean
    category?: { id: string; name: string; color: string; icon: string }
  }

  const transactions = computed<Txn[]>(() => result.value?.transactions || [])
  const categories = computed(() => catsResult.value?.categories || [])

  const filteredTransactions = computed(() =>
    transactions.value.filter((t) => {
      if (filterType.value && t.type !== filterType.value) return false
      if (filterCategory.value && t.category?.id !== filterCategory.value) return false
      if (search.value) {
        const q = search.value.toLowerCase()
        return t.notes?.toLowerCase().includes(q) || t.category?.name?.toLowerCase().includes(q)
      }
      return true
    })
  )

  const totalIncome = computed(() =>
    filteredTransactions.value.filter((t) => t.type === 'income').reduce((s, t) => s + t.amount, 0)
  )
  const totalExpense = computed(() =>
    filteredTransactions.value.filter((t) => t.type === 'expense').reduce((s, t) => s + t.amount, 0)
  )

  // ── Virtualizer ──────────────────────────────────────────────────────────────
  const scrollEl = ref<HTMLElement | null>(null)

  const rowVirtualizer = useVirtualizer(
    computed(() => ({
      count: filteredTransactions.value.length,
      getScrollElement: () => scrollEl.value,
      estimateSize: () => ROW_H,
      overscan: 8,
    }))
  )

  const virtualRows = computed(() => rowVirtualizer.value.getVirtualItems())
  const totalSize = computed(() => rowVirtualizer.value.getTotalSize())

  watch(filteredTransactions, () => {
    rowVirtualizer.value.scrollToIndex(0)
  })

  watch(filterRecurring, () => refetch())

  // ── Actions ──────────────────────────────────────────────────────────────────
  async function addTransaction(data: {
    amount: number
    date: string
    type: string
    categoryId: string | null
    paymentMethod: string | null
    notes: string | null
    isRecurring: boolean
  }) {
    try {
      await addMutate(data)
      showForm.value = false
      refetch()
      success('Transaction added')
    } catch {
      error('Failed to add transaction')
    }
  }

  async function voidTransaction(id: string) {
    const ok = await confirm(
      'Void this transaction?',
      'This marks the transaction as voided. The original record is kept for audit purposes.',
      { confirmText: 'Yes, void it', danger: true }
    )
    if (!ok) return
    try {
      await voidMutate({ id })
      refetch()
      success('Transaction voided')
    } catch {
      error('Failed to void transaction')
    }
  }

  function fmt(n: number) {
    return Math.abs(n).toLocaleString('en-US', {
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    })
  }
  function formatDate(d: string) {
    const [year, month, day] = d.split('-').map(Number)
    return new Date(year, month - 1, day).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  }
</script>

<style scoped>
  .transactions-page {
    display: flex;
    flex-direction: column;
    gap: 20px;
    height: 100%;
    overflow: hidden;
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

  /* ── Modal ── */
  .modal-overlay {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.45);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 200;
    padding: 16px;
  }
  .modal-card {
    background: white;
    border-radius: 16px;
    padding: 28px;
    width: 100%;
    max-width: 520px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
    max-height: 90vh;
    overflow-y: auto;
  }
  .modal-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 20px;
  }
  .modal-header h2 {
    font-size: 18px;
    color: var(--navy);
    margin: 0;
  }
  .modal-close {
    background: none;
    border: none;
    cursor: pointer;
    color: var(--gray-400);
    padding: 4px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .modal-close:hover { color: var(--navy); background: var(--gray-100); }
  .modal-fade-enter-active, .modal-fade-leave-active { transition: opacity 0.2s ease; }
  .modal-fade-enter-from, .modal-fade-leave-to { opacity: 0; }
  .modal-fade-enter-active .modal-card, .modal-fade-leave-active .modal-card { transition: transform 0.2s ease; }
  .modal-fade-enter-from .modal-card, .modal-fade-leave-to .modal-card { transform: translateY(-12px); }

  .filters {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    padding: 14px 20px;
  }
  .search-input {
    flex: 1;
    min-width: 200px;
  }
  .filter-select {
    width: auto;
  }

  /* Totals bar */
  .totals-bar {
    display: flex;
    align-items: center;
    padding: 14px 24px;
    gap: 0;
  }
  .total-item {
    flex: 1;
    text-align: center;
  }
  .total-num {
    display: block;
    font-size: 18px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    font-family: var(--font-sans);
    color: var(--navy);
    margin-top: 2px;
  }
  .total-divider {
    width: 1px;
    height: 36px;
    background: var(--gray-200);
    flex-shrink: 0;
  }
  .income-color {
    color: var(--teal) !important;
  }
  .expense-color {
    color: var(--alert-red) !important;
  }

  /* Table */
  .table-section {
    padding: 0;
    overflow: hidden;
    flex: 1;
    display: flex;
    flex-direction: column;
    min-height: 0;
  }
  .skeleton-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 16px 20px;
  }
  .empty-state {
    padding: 56px 24px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 14px;
    color: var(--gray-500);
  }

  /* Sticky header */
  .txn-thead {
    display: grid;
    grid-template-columns: 72px 140px 1fr 110px 110px 48px;
    padding: 0 16px;
    border-bottom: 1px solid var(--gray-200);
    background: var(--gray-100);
  }
  .th {
    padding: 10px 8px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--gray-500);
  }
  .th-amount {
    text-align: right;
  }
  .th-action {
    text-align: center;
  }

  /* Virtual scroll — fills all remaining height in the table section */
  .virtual-scroll {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    overflow-x: hidden;
    overscroll-behavior: contain;
  }
  .virtual-scroll::-webkit-scrollbar {
    width: 6px;
  }
  .virtual-scroll::-webkit-scrollbar-track {
    background: transparent;
  }
  .virtual-scroll::-webkit-scrollbar-thumb {
    background: var(--gray-300);
    border-radius: 3px;
  }

  /* Row */
  .txn-row {
    display: grid;
    grid-template-columns: 72px 140px 1fr 110px 110px 48px;
    padding: 0 16px;
    border-bottom: 1px solid var(--gray-100);
    height: 52px;
    align-items: center;
    transition: background 120ms ease;
  }
  .txn-row:hover {
    background: var(--gray-100);
  }

  .td {
    padding: 0 8px;
    font-size: 14px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .td-date {
    font-variant-numeric: tabular-nums;
    font-size: 13px;
  }
  .td-amount {
    font-weight: 500;
    font-variant-numeric: tabular-nums;
    text-align: right;
  }
  .td-method {
    font-size: 13px;
    color: var(--gray-500);
  }
  .td-notes {
    color: var(--gray-600);
  }
  .td-action {
    display: flex;
    justify-content: center;
  }

  .cat-tag {
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .cat-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex-shrink: 0;
  }

  .void-btn {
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
      color 150ms,
      background 150ms;
  }
  .void-btn:hover {
    color: var(--alert-red);
    background: #fdecea;
  }

  /* Transitions */
  .slide-enter-active,
  .slide-leave-active {
    transition: all 0.2s ease;
  }
  .slide-enter-from,
  .slide-leave-to {
    opacity: 0;
    transform: translateY(-8px);
  }

  /* a11y */
  .sr-only {
    position: absolute;
    width: 1px;
    height: 1px;
    padding: 0;
    margin: -1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
    border: 0;
  }

  @media (max-width: 768px) {
    .transactions-page {
      overflow: visible;
      height: auto;
    }
    .table-section {
      overflow: visible;
      flex: none;
    }
    .mobile-list {
      display: block;
      overflow: visible;
    }
    .txn-thead,
    .txn-row {
      grid-template-columns: 64px 1fr 100px 40px;
    }
    .th-notes,
    .td-notes,
    .th-method,
    .td-method {
      display: none;
    }
    .totals-bar {
      gap: 0;
      flex-wrap: wrap;
    }
    .total-divider {
      display: none;
    }
    .total-item {
      flex: 0 0 50%;
      padding: 8px 0;
      border-bottom: 1px solid var(--gray-100);
    }
  }
</style>
