import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

interface User {
  id: string
  email: string
  fullName: string | null
  timezone: string
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem('ff_token'))
  const user = ref<User | null>(null)

  const isAuthenticated = computed(() => !!token.value)

  function setAuth(newToken: string, newUser: User) {
    token.value = newToken
    user.value = newUser
    localStorage.setItem('ff_token', newToken)
  }

  function logout() {
    token.value = null
    user.value = null
    localStorage.removeItem('ff_token')
  }

  return { token, user, isAuthenticated, setAuth, logout }
})
