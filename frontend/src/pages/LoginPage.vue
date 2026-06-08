<template>
  <div class="login-page">
    <div class="login-left" aria-hidden="true">
      <div class="login-brand">
        <AppLogo :width="180" :height="44" :light="true" />
        <p class="brand-tagline">Financial clarity starts here.</p>
      </div>
      <div class="brand-feature" v-for="f in features" :key="f">
        <svg
          width="16"
          height="16"
          viewBox="0 0 24 24"
          fill="none"
          stroke="#1A9974"
          stroke-width="2.5"
          aria-hidden="true"
        >
          <polyline points="20 6 9 17 4 12" />
        </svg>
        {{ f }}
      </div>
    </div>

    <main class="login-right" role="main">
      <div class="login-form-wrap">
        <div class="login-mobile-logo">
          <AppLogo :width="160" :height="38" />
        </div>

        <div class="login-header">
          <h1>{{ isRegister ? 'Create your account' : 'Welcome back' }}</h1>
          <p class="muted">
            {{
              isRegister
                ? 'Start tracking your cashflow in minutes.'
                : 'Sign in to your FinanceFlow account.'
            }}
          </p>
        </div>

        <form
          class="auth-form"
          @submit.prevent="submit"
          novalidate
          :aria-label="isRegister ? 'Registration form' : 'Login form'"
        >
          <div v-if="isRegister" class="form-group">
            <label class="form-label" for="full-name">Full name</label>
            <input
              id="full-name"
              v-model="form.fullName"
              type="text"
              class="form-input"
              placeholder="Alex Johnson"
              autocomplete="name"
            />
          </div>

          <div class="form-group">
            <label class="form-label" for="email"
              >Email <span style="color: var(--alert-red)">*</span></label
            >
            <input
              id="email"
              v-model="form.email"
              type="email"
              class="form-input"
              placeholder="you@example.com"
              required
              autocomplete="email"
              :aria-invalid="!!errors.email"
              :aria-describedby="errors.email ? 'email-error' : undefined"
            />
            <span v-if="errors.email" id="email-error" class="form-error" role="alert">{{
              errors.email
            }}</span>
          </div>

          <div class="form-group">
            <label class="form-label" for="password"
              >Password <span style="color: var(--alert-red)">*</span></label
            >
            <div style="position: relative">
              <input
                id="password"
                v-model="form.password"
                :type="showPassword ? 'text' : 'password'"
                class="form-input"
                placeholder="••••••••"
                required
                autocomplete="current-password"
                :aria-invalid="!!errors.password"
              />
              <button
                type="button"
                class="password-toggle"
                @click="showPassword = !showPassword"
                :aria-label="showPassword ? 'Hide password' : 'Show password'"
              >
                <svg
                  v-if="!showPassword"
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  aria-hidden="true"
                >
                  <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
                  <circle cx="12" cy="12" r="3" />
                </svg>
                <svg
                  v-else
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  aria-hidden="true"
                >
                  <path
                    d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"
                  />
                  <path
                    d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"
                  />
                  <line x1="1" y1="1" x2="23" y2="23" />
                </svg>
              </button>
            </div>
            <span v-if="errors.password" class="form-error" role="alert">{{
              errors.password
            }}</span>
          </div>

          <div v-if="apiError" class="api-error" role="alert">
            <svg
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              aria-hidden="true"
            >
              <circle cx="12" cy="12" r="10" />
              <line x1="12" y1="8" x2="12" y2="12" />
              <line x1="12" y1="16" x2="12.01" y2="16" />
            </svg>
            {{ apiError }}
          </div>

          <button type="submit" class="btn btn-primary submit-btn" :disabled="loading">
            <span v-if="loading" class="spinner" aria-hidden="true"></span>
            {{ loading ? 'Please wait...' : isRegister ? 'Create account' : 'Sign in' }}
          </button>
        </form>

        <div class="auth-switch">
          {{ isRegister ? 'Already have an account?' : "Don't have an account?" }}
          <button class="switch-btn" @click="toggleMode">
            {{ isRegister ? 'Sign in' : 'Create one' }}
          </button>
        </div>

        <div class="demo-hint">
          <svg
            width="14"
            height="14"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            aria-hidden="true"
          >
            <circle cx="12" cy="12" r="10" />
            <path d="M12 16v-4" />
            <path d="M12 8h.01" />
          </svg>
          <span>Demo: register with any email + password</span>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
  import { reactive, ref, computed, onMounted } from 'vue'
  import { useRoute, useRouter } from 'vue-router'
  import { useMutation } from '@vue/apollo-composable'
  import { LOGIN_MUTATION, REGISTER_MUTATION } from '@/graphql/mutations'
  import { useAuthStore } from '@/stores/auth'
  import AppLogo from '@/components/AppLogo.vue'

  const route = useRoute()
  const router = useRouter()
  const authStore = useAuthStore()

  const isRegister = ref(route.query.register === '1')
  const showPassword = ref(false)
  const apiError = ref('')

  const form = reactive({ email: '', password: '', fullName: '' })
  const errors = reactive({ email: '', password: '' })

  const { mutate: loginMutate, loading: loginLoading } = useMutation(LOGIN_MUTATION)
  const { mutate: registerMutate, loading: registerLoading } = useMutation(REGISTER_MUTATION)

  const loading = computed(() => loginLoading.value || registerLoading.value)

  function toggleMode() {
    isRegister.value = !isRegister.value
    apiError.value = ''
    Object.assign(errors, { email: '', password: '' })
  }

  function validate(): boolean {
    errors.email = ''
    errors.password = ''
    if (!form.email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) {
      errors.email = 'Enter a valid email address'
      return false
    }
    if (!form.password || form.password.length < 6) {
      errors.password = 'Password must be at least 6 characters'
      return false
    }
    return true
  }

  async function submit() {
    if (!validate()) return
    apiError.value = ''
    try {
      let result
      if (isRegister.value) {
        result = await registerMutate({
          email: form.email,
          password: form.password,
          fullName: form.fullName || null,
        })
        const data = result?.data?.register
        if (data) {
          authStore.setAuth(data.token, data.user)
          router.push('/dashboard')
        }
      } else {
        result = await loginMutate({ email: form.email, password: form.password })
        const data = result?.data?.login
        if (data) {
          authStore.setAuth(data.token, data.user)
          router.push('/dashboard')
        }
      }
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : String(e)
      apiError.value = msg.includes('credentials')
        ? 'Invalid email or password.'
        : msg.includes('registered')
          ? 'This email is already registered.'
          : 'Something went wrong. Please try again.'
    }
  }

  const features = [
    'Cashflow forecasting, not just totals',
    'Behavioral pattern detection',
    'Budget traffic lights with projections',
    'Recurring payment radar',
    'Financial health score A/B/C',
  ]
</script>

<style scoped>
  .login-page {
    display: grid;
    grid-template-columns: 1fr 1fr;
    min-height: 100dvh;
  }

  .login-left {
    background: var(--navy);
    padding: 48px 56px;
    display: flex;
    flex-direction: column;
    gap: 16px;
    justify-content: center;
  }
  .login-brand {
    margin-bottom: 24px;
  }
  .brand-tagline {
    color: rgba(255, 255, 255, 0.6);
    font-size: 18px;
    margin-top: 16px;
    font-family: var(--font-serif);
  }
  .brand-feature {
    display: flex;
    align-items: center;
    gap: 10px;
    color: rgba(255, 255, 255, 0.75);
    font-size: 14px;
  }

  .login-right {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 48px 32px;
    background: var(--off-white);
  }

  .login-form-wrap {
    width: 100%;
    max-width: 400px;
    display: flex;
    flex-direction: column;
    gap: 24px;
  }
  .login-mobile-logo {
    display: none;
  }

  .login-header {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .login-header h1 {
    font-size: 28px;
  }

  .auth-form {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .password-toggle {
    position: absolute;
    right: 12px;
    top: 50%;
    transform: translateY(-50%);
    background: none;
    border: none;
    color: var(--gray-500);
    cursor: pointer;
    padding: 4px;
    display: flex;
    align-items: center;
    min-height: 44px;
    min-width: 44px;
    justify-content: center;
  }

  .api-error {
    display: flex;
    align-items: center;
    gap: 8px;
    background: #fdecea;
    color: var(--alert-red);
    padding: 10px 14px;
    border-radius: var(--radius);
    font-size: 13px;
  }

  .submit-btn {
    width: 100%;
    justify-content: center;
  }

  .auth-switch {
    text-align: center;
    font-size: 14px;
    color: var(--gray-600);
  }
  .switch-btn {
    background: none;
    border: none;
    color: var(--slate-blue);
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    text-decoration: underline;
  }

  .demo-hint {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: var(--gray-500);
    background: var(--gray-100);
    padding: 8px 12px;
    border-radius: var(--radius-sm);
    justify-content: center;
  }

  .spinner {
    width: 14px;
    height: 14px;
    border: 2px solid rgba(255, 255, 255, 0.3);
    border-top-color: white;
    border-radius: 50%;
    animation: spin 0.6s linear infinite;
  }
  @keyframes spin {
    to {
      transform: rotate(360deg);
    }
  }

  @media (max-width: 768px) {
    .login-page {
      grid-template-columns: 1fr;
    }
    .login-left {
      display: none;
    }
    .login-mobile-logo {
      display: block;
    }
    .login-right {
      align-items: flex-start;
      padding: 32px 20px;
    }
  }
</style>
