<template>
  <form class="transaction-form" @submit.prevent="submit" novalidate aria-label="Add transaction">
    <div class="form-row">
      <div class="form-group">
        <label class="form-label" for="txn-type"
          >Type <span class="req" aria-label="required">*</span></label
        >
        <div class="type-toggle" role="radiogroup" aria-label="Transaction type">
          <button
            type="button"
            class="type-btn"
            :class="{ active: form.type === 'expense' }"
            @click="form.type = 'expense'"
            role="radio"
            :aria-checked="form.type === 'expense'"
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
              <polyline points="23 18 13.5 8.5 8.5 13.5 1 6" />
            </svg>
            Expense
          </button>
          <button
            type="button"
            class="type-btn income"
            :class="{ active: form.type === 'income' }"
            @click="form.type = 'income'"
            role="radio"
            :aria-checked="form.type === 'income'"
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
              <polyline points="23 6 13.5 15.5 8.5 10.5 1 18" />
            </svg>
            Income
          </button>
        </div>
      </div>

      <div class="form-group">
        <label class="form-label" for="txn-amount"
          >Amount <span class="req" aria-label="required">*</span></label
        >
        <div class="input-prefix">
          <span class="prefix" aria-hidden="true">$</span>
          <input
            id="txn-amount"
            v-model.number="form.amount"
            type="number"
            step="0.01"
            min="0.01"
            class="form-input with-prefix"
            placeholder="0.00"
            required
            :aria-invalid="!!errors.amount"
            :aria-describedby="errors.amount ? 'amount-error' : undefined"
          />
        </div>
        <span v-if="errors.amount" id="amount-error" class="form-error" role="alert">{{
          errors.amount
        }}</span>
      </div>
    </div>

    <div class="form-row">
      <div class="form-group">
        <label class="form-label" for="txn-date"
          >Date <span class="req" aria-label="required">*</span></label
        >
        <input
          id="txn-date"
          v-model="form.date"
          type="date"
          class="form-input"
          required
          :aria-invalid="!!errors.date"
        />
        <span v-if="errors.date" class="form-error" role="alert">{{ errors.date }}</span>
      </div>

      <div class="form-group">
        <label class="form-label" for="txn-category">Category</label>
        <select id="txn-category" v-model="form.categoryId" class="form-input">
          <option value="">
            {{ filteredCategories.length ? 'Select category' : 'No categories available' }}
          </option>
          <option v-for="cat in filteredCategories" :key="cat.id" :value="cat.id">
            {{ cat.name }}
          </option>
        </select>
      </div>
    </div>

    <div class="form-row">
      <div class="form-group">
        <label class="form-label" for="txn-method">Payment Method</label>
        <select id="txn-method" v-model="form.paymentMethod" class="form-input">
          <option value="">Select method</option>
          <option value="card">Credit/Debit Card</option>
          <option value="cash">Cash</option>
          <option value="transfer">Bank Transfer</option>
          <option value="check">Check</option>
        </select>
      </div>

      <div class="form-group">
        <label class="form-label" for="txn-notes">Notes</label>
        <input
          id="txn-notes"
          v-model="form.notes"
          type="text"
          class="form-input"
          placeholder="Optional note..."
          maxlength="200"
        />
      </div>
    </div>

    <div class="recurring-row">
      <label class="recurring-label">
        <input type="checkbox" v-model="form.isRecurring" class="recurring-checkbox" />
        <span>Mark as recurring payment</span>
      </label>
    </div>

    <div class="form-actions">
      <button type="button" class="btn btn-outline" @click="$emit('cancel')">Cancel</button>
      <button type="submit" class="btn btn-primary" :disabled="loading">
        <span v-if="loading" class="spinner" aria-hidden="true"></span>
        {{ loading ? 'Adding...' : 'Add Transaction' }}
      </button>
    </div>
  </form>
</template>

<script setup lang="ts">
  import { reactive, ref, computed, watch } from 'vue'

  const props = defineProps<{
    categories: Array<{ id: string; name: string; color: string; icon: string }>
    loading?: boolean
  }>()

  const emit = defineEmits<{
    submit: [
      data: {
        amount: number
        date: string
        type: string
        categoryId: string | null
        paymentMethod: string | null
        notes: string | null
        isRecurring: boolean
      },
    ]
    cancel: []
  }>()

  function localToday(): string {
    const d = new Date()
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
  }
  const today = localToday()

  // Known income category name patterns (case-insensitive)
  const INCOME_KEYWORDS = [
    'salary',
    'freelance',
    'income',
    'wage',
    'dividend',
    'rental',
    'refund',
    'bonus',
    'investment',
    'interest',
  ]

  function isIncomeCategory(name: string): boolean {
    const lower = name.toLowerCase()
    return INCOME_KEYWORDS.some((k) => lower.includes(k))
  }

  const filteredCategories = computed(() => {
    return props.categories.filter((cat) =>
      form.type === 'income' ? isIncomeCategory(cat.name) : !isIncomeCategory(cat.name)
    )
  })

  const form = reactive({
    type: 'expense' as 'expense' | 'income',
    amount: null as number | null,
    date: today,
    categoryId: '',
    paymentMethod: '',
    notes: '',
    isRecurring: false,
  })

  // Reset category when type changes so an income category isn't selected for an expense
  watch(
    () => form.type,
    () => {
      form.categoryId = ''
    }
  )

  const errors = reactive({ amount: '', date: '' })

  function validate(): boolean {
    errors.amount = ''
    errors.date = ''
    if (!form.amount || form.amount <= 0) {
      errors.amount = 'Enter a valid amount greater than 0'
      return false
    }
    if (!form.date) {
      errors.date = 'Date is required'
      return false
    }
    return true
  }

  function submit() {
    if (!validate()) return
    emit('submit', {
      amount: form.amount!,
      date: form.date,
      type: form.type,
      categoryId: form.categoryId || null,
      paymentMethod: form.paymentMethod || null,
      notes: form.notes || null,
      isRecurring: form.isRecurring,
    })
    Object.assign(form, {
      amount: null,
      notes: '',
      categoryId: '',
      paymentMethod: '',
      date: today,
      isRecurring: false,
    })
  }
</script>

<style scoped>
  .transaction-form {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .form-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
  }

  .type-toggle {
    display: flex;
    border: 1.5px solid var(--gray-300);
    border-radius: var(--radius);
    overflow: hidden;
  }
  .type-btn {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 10px;
    background: transparent;
    color: var(--gray-500);
    font-size: 13px;
    font-weight: 500;
    transition: all var(--transition);
    border: none;
    cursor: pointer;
  }
  .type-btn.active {
    background: var(--alert-red);
    color: white;
  }
  .type-btn.income.active {
    background: var(--teal);
    color: white;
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
    font-size: 15px;
    pointer-events: none;
  }
  .with-prefix {
    padding-left: 28px;
  }

  .recurring-row {
    display: flex;
    align-items: center;
  }
  .recurring-label {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    color: var(--gray-600);
    cursor: pointer;
    user-select: none;
  }
  .recurring-checkbox {
    width: 15px;
    height: 15px;
    accent-color: var(--teal);
    cursor: pointer;
  }

  .form-actions {
    display: flex;
    gap: 10px;
    justify-content: flex-end;
    padding-top: 4px;
  }

  .req {
    color: var(--alert-red);
    margin-left: 2px;
  }

  .spinner {
    width: 14px;
    height: 14px;
    border: 2px solid rgba(255, 255, 255, 0.3);
    border-top-color: white;
    border-radius: 50%;
    animation: spin 0.6s linear infinite;
    display: inline-block;
  }
  @keyframes spin {
    to {
      transform: rotate(360deg);
    }
  }

  @media (max-width: 600px) {
    .form-row {
      grid-template-columns: 1fr;
    }
  }
</style>
