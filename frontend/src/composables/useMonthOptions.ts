import { computed } from 'vue'

// All months from June 2025 (seed start) to current month
export function useMonthOptions() {
  const monthOptions = computed(() => {
    const opts: { value: string; label: string }[] = []
    const start = new Date(2025, 5, 1) // June 2025
    const now = new Date()
    let d = new Date(now.getFullYear(), now.getMonth(), 1)
    while (d >= start) {
      opts.push({
        value: `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`,
        label: d.toLocaleDateString('en-US', { month: 'long', year: 'numeric' }),
      })
      d = new Date(d.getFullYear(), d.getMonth() - 1, 1)
    }
    return opts
  })

  function currentMonthYear() {
    const d = new Date()
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`
  }

  function monthLabel(monthYear: string) {
    const [y, m] = monthYear.split('-')
    return new Date(Number(y), Number(m) - 1, 1).toLocaleDateString('en-US', {
      month: 'long',
      year: 'numeric',
    })
  }

  return { monthOptions, currentMonthYear, monthLabel }
}
