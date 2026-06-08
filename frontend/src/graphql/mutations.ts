import { gql } from '@apollo/client/core'

export const LOGIN_MUTATION = gql`
  mutation Login($email: String!, $password: String!) {
    login(email: $email, password: $password) {
      token
      user {
        id
        email
        fullName
        timezone
      }
    }
  }
`

export const REGISTER_MUTATION = gql`
  mutation Register($email: String!, $password: String!, $fullName: String) {
    register(email: $email, password: $password, fullName: $fullName) {
      token
      user {
        id
        email
        fullName
        timezone
      }
    }
  }
`

export const ADD_TRANSACTION_MUTATION = gql`
  mutation AddTransaction(
    $amount: Float!
    $date: Date!
    $type: String!
    $categoryId: UUID
    $paymentMethod: String
    $notes: String
    $isRecurring: Boolean
  ) {
    addTransaction(
      amount: $amount
      date: $date
      type: $type
      categoryId: $categoryId
      paymentMethod: $paymentMethod
      notes: $notes
      isRecurring: $isRecurring
    ) {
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

export const VOID_TRANSACTION_MUTATION = gql`
  mutation VoidTransaction($id: UUID!) {
    voidTransaction(id: $id)
  }
`

export const CREATE_CATEGORY_MUTATION = gql`
  mutation CreateCategory($name: String!, $color: String, $icon: String) {
    createCategory(name: $name, color: $color, icon: $icon) {
      id
      name
      color
      icon
    }
  }
`

export const SET_BUDGET_MUTATION = gql`
  mutation SetBudget($categoryId: UUID!, $monthlyLimit: Float!, $monthYear: String!) {
    setBudget(categoryId: $categoryId, monthlyLimit: $monthlyLimit, monthYear: $monthYear) {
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

export const ADD_RECURRING_PAYMENT_MUTATION = gql`
  mutation AddRecurringPayment(
    $name: String!
    $amount: Float!
    $schedule: String!
    $nextDate: Date!
    $categoryId: UUID
  ) {
    addRecurringPayment(
      name: $name
      amount: $amount
      schedule: $schedule
      nextDate: $nextDate
      categoryId: $categoryId
    ) {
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

export const DELETE_RECURRING_PAYMENT_MUTATION = gql`
  mutation DeleteRecurringPayment($id: UUID!) {
    deleteRecurringPayment(id: $id)
  }
`
