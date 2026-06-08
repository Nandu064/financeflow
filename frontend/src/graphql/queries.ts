import { gql } from '@apollo/client/core'

export const ME_QUERY = gql`
  query Me {
    me {
      id
      email
      fullName
      timezone
    }
  }
`

export const TRANSACTIONS_QUERY = gql`
  query Transactions($monthYear: String, $limit: Int, $offset: Int, $isRecurring: Boolean) {
    transactions(monthYear: $monthYear, limit: $limit, offset: $offset, isRecurring: $isRecurring) {
      id
      amount
      date
      type
      paymentMethod
      notes
      isVoid
      isRecurring
      category {
        id
        name
        color
        icon
      }
    }
  }
`

export const CATEGORIES_QUERY = gql`
  query Categories {
    categories {
      id
      name
      color
      icon
    }
  }
`

export const BUDGETS_QUERY = gql`
  query Budgets($monthYear: String!) {
    budgets(monthYear: $monthYear) {
      id
      monthYear
      monthlyLimit
      spent
      status
      category {
        id
        name
        color
        icon
      }
    }
  }
`

export const RECURRING_PAYMENTS_QUERY = gql`
  query RecurringPayments {
    recurringPayments {
      id
      name
      amount
      schedule
      nextDate
      category {
        id
        name
        color
        icon
      }
    }
  }
`

export const MONTHLY_SUMMARY_QUERY = gql`
  query MonthlySummary($monthYear: String!) {
    monthlySummary(monthYear: $monthYear) {
      monthYear
      totalIncome
      totalExpense
      net
      budgetAdherenceScore
    }
  }
`

export const INSIGHTS_QUERY = gql`
  query Insights($monthYear: String!) {
    insights(monthYear: $monthYear) {
      type
      severity
      message
      supportingData
    }
  }
`

export const CASHFLOW_FORECAST_QUERY = gql`
  query CashflowForecast($monthYear: String!) {
    cashflowForecast(monthYear: $monthYear) {
      date
      balance
      projected
    }
  }
`

export const HEALTH_SCORE_QUERY = gql`
  query HealthScore($monthYear: String!) {
    healthScore(monthYear: $monthYear) {
      grade
      score
      savingsRate
      budgetAdherence
      recurringRatio
    }
  }
`
