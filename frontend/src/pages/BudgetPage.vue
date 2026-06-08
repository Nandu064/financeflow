<template>
  <AppLayout>
    <div class="budget-page">
      <header class="page-header">
        <div>
          <h1 class="page-title">Budget Planner</h1>
          <p class="muted">
            {{ currentMonthLabel }} — Traffic light warnings at 70%, 90%, and 100%
          </p>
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
            Set Budget
          </button>
        </div>
      </header>

      <!-- Set Budget Modal -->
      <Teleport to="body">
        <Transition name="modal-fade">
          <div v-if="showForm" class="modal-overlay" @click.self="showForm = false" role="dialog" aria-modal="true" aria-labelledby="budget-form-title">
            <div class="modal-card">
              <div class="modal-header">
                <h2 id="budget-form-title">Set Category Budget</h2>
                <button class="modal-close" @click="showForm = false" aria-label="Close">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                    <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
                  </svg>
                </button>
              </div>
              <form class="budget-form" @submit.prevent="setBudget" novalidate>
                <div class="form-row">
                  <div class="form-group">
                    <label class="form-label" for="budget-category">Category <span style="color: var(--alert-red)">*</span></label>
                    <select id="budget-category" v-model="budgetForm.categoryId" class="form-input" required :aria-invalid="!!budgetErrors.category">
                      <option value="">Select a category</option>
                      <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
                    </select>
                    <span v-if="budgetErrors.category" class="form-error" role="alert">{{ budgetErrors.category }}</span>
                  </div>
                  <div class="form-group">
                    <label class="form-label" for="budget-limit">Monthly Limit <span style="color: var(--alert-red)">*</span></label>
                    <div class="input-prefix">
                      <span class="prefix" aria-hidden="true">$</span>
                      <input id="budget-limit" v-model.number="budgetForm.limit" type="number" min="1" class="form-input with-prefix" placeholder="500" required />
                    </div>
                    <span v-if="budgetErrors.limit" class="form-error" role="alert">{{ budgetErrors.limit }}</span>
                  </div>
                </div>
                <div class="form-actions">
                  <button type="button" class="btn btn-outline" @click="showForm = false">Cancel</button>
                  <button type="submit" class="btn btn-primary" :disabled="setBudgetLoading">
                    {{ setBudgetLoading ? 'Saving...' : 'Save Budget' }}
                  </button>
                </div>
              </form>
              <!-- Quick add category -->
              <div class="quick-add-cat">
                <span class="muted">No category? </span>
                <form class="inline-form" @submit.prevent="addCategory">
                  <input v-model="newCatName" type="text" class="form-input inline-input" placeholder="New category name" maxlength="50" />
                  <input v-model="newCatColor" type="color" class="color-picker" aria-label="Category color" />
                  <button type="submit" class="btn btn-outline btn-sm" :disabled="!newCatName">Add</button>
                </form>
              </div>
            </div>
          </div>
        </Transition>
      </Teleport>

      <!-- Budget grid -->
      <div v-if="loading" class="budget-grid">
        <div
          v-for="i in 4"
          :key="i"
          class="skeleton"
          style="height: 160px; border-radius: 12px"
        ></div>
      </div>

      <div v-else-if="budgets.length" class="budget-grid">
        <BudgetCard
          v-for="b in budgets"
          :key="b.id"
          :budget="b"
          :days-elapsed="daysElapsed"
          :days-in-month="daysInMonth"
        />
      </div>

      <div v-else class="empty-state card">
        <svg
          width="48"
          height="48"
          viewBox="0 0 24 24"
          fill="none"
          stroke="var(--gray-300)"
          stroke-width="1.5"
          aria-hidden="true"
        >
          <circle cx="12" cy="12" r="10" />
          <polyline points="12 6 12 12 16 14" />
        </svg>
        <h3 style="color: var(--navy)">No budgets set yet</h3>
        <p class="muted">
          Set monthly limits per category to track your spending with traffic light warnings.
        </p>
        <button class="btn btn-primary" @click="showForm = true">Create first budget</button>
      </div>

      <!-- Summary bar -->
      <section v-if="budgets.length" class="summary-bar card" aria-label="Budget summary">
        <div class="summary-item">
          <div class="label">TOTAL BUDGETED</div>
          <div class="metric">${{ fmt(totalBudgeted) }}</div>
        </div>
        <div class="summary-item">
          <div class="label">TOTAL SPENT</div>
          <div class="metric expense-color">${{ fmt(totalSpent) }}</div>
        </div>
        <div class="summary-item">
          <div class="label">REMAINING</div>
          <div class="metric" :class="totalRemaining >= 0 ? 'income-color' : 'expense-color'">
            ${{ fmt(Math.abs(totalRemaining)) }}
          </div>
        </div>
        <div class="summary-item">
          <div class="label">ON TRACK</div>
          <div class="metric">{{ onTrackCount }}/{{ budgets.length }}</div>
        </div>
      </section>
    </div>
  </AppLayout>
</template>

<script setup lang="ts">
  import { ref, computed, reactive } from 'vue'
  import { useQuery, useMutation } from '@vue/apollo-composable'
  import AppLayout from '@/components/AppLayout.vue'
  import BudgetCard from '@/components/BudgetCard.vue'
  import { BUDGETS_QUERY, CATEGORIES_QUERY } from '@/graphql/queries'
  import { SET_BUDGET_MUTATION, CREATE_CATEGORY_MUTATION } from '@/graphql/mutations'
  import { useAlert } from '@/composables/useAlert'
  import { useMonthOptions } from '@/composables/useMonthOptions'

  const { success, error } = useAlert()
  const { monthOptions, currentMonthYear, monthLabel } = useMonthOptions()

  const selectedMonth = ref(currentMonthYear())
  const showForm = ref(false)

  const currentMonthLabel = computed(() => monthLabel(selectedMonth.value))

  const today = new Date()
  const daysElapsed = today.getDate()
  const daysInMonth = new Date(today.getFullYear(), today.getMonth() + 1, 0).getDate()

  const { result, loading, refetch } = useQuery(BUDGETS_QUERY, () => ({
    monthYear: selectedMonth.value,
  }))
  const { result: catsResult, refetch: refetchCats } = useQuery(CATEGORIES_QUERY)
  const { mutate: setBudgetMutate, loading: setBudgetLoading } = useMutation(SET_BUDGET_MUTATION)
  const { mutate: addCategoryMutate } = useMutation(CREATE_CATEGORY_MUTATION)

  type Budget = {
    id: string
    monthYear: string
    monthlyLimit: number
    spent: number
    status: 'green' | 'yellow' | 'red'
    category: { id: string; name: string; color: string; icon: string }
  }
  const budgets = computed<Budget[]>(() => result.value?.budgets || [])
  const categories = computed(() => catsResult.value?.categories || [])

  const budgetForm = reactive({ categoryId: '', limit: null as number | null })
  const budgetErrors = reactive({ category: '', limit: '' })
  const newCatName = ref('')
  const newCatColor = ref('#2E6DA4')

  const totalBudgeted = computed(() => budgets.value.reduce((s, b) => s + b.monthlyLimit, 0))
  const totalSpent = computed(() => budgets.value.reduce((s, b) => s + b.spent, 0))
  const totalRemaining = computed(() => totalBudgeted.value - totalSpent.value)
  const onTrackCount = computed(() => budgets.value.filter((b) => b.status === 'green').length)

  function validateBudget(): boolean {
    budgetErrors.category = ''
    budgetErrors.limit = ''
    if (!budgetForm.categoryId) {
      budgetErrors.category = 'Select a category'
      return false
    }
    if (!budgetForm.limit || budgetForm.limit <= 0) {
      budgetErrors.limit = 'Enter a valid limit'
      return false
    }
    return true
  }

  async function setBudget() {
    if (!validateBudget()) return
    try {
      await setBudgetMutate({
        categoryId: budgetForm.categoryId,
        monthlyLimit: budgetForm.limit,
        monthYear: selectedMonth.value,
      })
      showForm.value = false
      refetch()
      budgetForm.categoryId = ''
      budgetForm.limit = null
      success('Budget saved')
    } catch {
      error('Failed to save budget')
    }
  }

  async function addCategory() {
    if (!newCatName.value) return
    try {
      await addCategoryMutate({ name: newCatName.value, color: newCatColor.value })
      newCatName.value = ''
      refetchCats()
      success('Category created')
    } catch {
      error('Failed to create category')
    }
  }

  function fmt(n: number) {
    return Math.abs(n).toLocaleString('en-US', {
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    })
  }
</script>

<style scoped>
  .budget-page {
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
  .header-actions {
    display: flex;
    gap: 10px;
    align-items: center;
  }
  .section-heading {
    font-size: 18px;
  }
  .form-section {
  }
  .budget-form {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .form-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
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
  .quick-add-cat {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid var(--gray-200);
    flex-wrap: wrap;
  }
  .inline-form {
    display: flex;
    align-items: center;
    gap: 8px;
    flex: 1;
  }
  .inline-input {
    flex: 1;
    max-width: 200px;
  }
  .color-picker {
    width: 36px;
    height: 36px;
    border: 1.5px solid var(--gray-300);
    border-radius: var(--radius-sm);
    cursor: pointer;
    padding: 2px;
  }
  .btn-sm {
    padding: 8px 14px;
    font-size: 13px;
    min-height: 36px;
  }
  .budget-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
  }
  .empty-state {
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
    padding: 56px 24px;
  }
  .summary-bar {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0;
    padding: 20px 28px;
  }
  .summary-item {
    text-align: center;
  }
  .summary-item:not(:last-child) {
    border-right: 1px solid var(--gray-200);
  }
  .income-color {
    color: var(--teal);
  }
  .expense-color {
    color: var(--alert-red);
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
    .budget-grid {
      grid-template-columns: 1fr;
    }
    .form-row {
      grid-template-columns: 1fr;
    }
    .summary-bar {
      grid-template-columns: repeat(2, 1fr);
    }
    .summary-item {
      border-right: none !important;
      border-bottom: 1px solid var(--gray-200);
      padding: 12px 0;
    }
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
    max-width: 480px;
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
  .modal-header h2 { font-size: 18px; color: var(--navy); margin: 0; }
  .modal-close {
    background: none; border: none; cursor: pointer;
    color: var(--gray-400); padding: 4px; border-radius: 6px;
    display: flex; align-items: center; justify-content: center;
  }
  .modal-close:hover { color: var(--navy); background: var(--gray-100); }
  .modal-fade-enter-active, .modal-fade-leave-active { transition: opacity 0.2s ease; }
  .modal-fade-enter-from, .modal-fade-leave-to { opacity: 0; }
</style>
