<template>
  <div class="landing">
    <!-- Nav -->
    <header class="landing-nav" role="banner">
      <div class="nav-inner">
        <AppLogo :width="160" :height="38" />
        <nav class="nav-links" role="navigation" aria-label="Site navigation">
          <a href="#features">Features</a>
          <a href="#how-it-works">How it works</a>
          <router-link to="/login" class="btn btn-outline nav-signin">Sign in</router-link>
          <router-link to="/login?register=1" class="btn btn-primary">Get started free</router-link>
        </nav>
        <button
          class="mobile-menu-btn"
          @click="mobileMenuOpen = !mobileMenuOpen"
          aria-label="Toggle menu"
          :aria-expanded="mobileMenuOpen"
        >
          <svg
            width="22"
            height="22"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            aria-hidden="true"
          >
            <line x1="3" y1="6" x2="21" y2="6" />
            <line x1="3" y1="12" x2="21" y2="12" />
            <line x1="3" y1="18" x2="21" y2="18" />
          </svg>
        </button>
      </div>
      <div
        v-if="mobileMenuOpen"
        class="mobile-menu"
        role="navigation"
        aria-label="Mobile navigation"
      >
        <div class="mobile-nav-links">
          <a href="#features" @click="mobileMenuOpen = false">Features</a>
          <a href="#how-it-works" @click="mobileMenuOpen = false">How it works</a>
        </div>
        <div class="mobile-nav-actions">
          <router-link to="/login" class="btn btn-outline mobile-btn">Sign in</router-link>
          <router-link to="/login?register=1" class="btn btn-primary mobile-btn"
            >Get started free</router-link
          >
        </div>
      </div>
    </header>

    <!-- Hero -->
    <section class="hero" aria-labelledby="hero-headline">
      <div class="hero-inner">
        <div class="hero-badge">
          <span class="status-dot green"></span>
          Free to use — no credit card required
        </div>
        <h1 id="hero-headline" class="hero-headline">
          Stop looking in the<br />
          <em class="hero-accent">rearview mirror.</em>
        </h1>
        <p class="hero-sub">
          FinanceFlow is a personal cashflow intelligence app. It helps you understand spending
          behavior, predict upcoming cashflow pressure, and make better decisions — before the month
          becomes stressful.
        </p>
        <div class="hero-actions">
          <router-link to="/login?register=1" class="btn btn-primary btn-lg">
            Start for free
            <svg
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              aria-hidden="true"
            >
              <polyline points="9 18 15 12 9 6" />
            </svg>
          </router-link>
          <a href="#features" class="btn btn-outline btn-lg">See features</a>
        </div>
        <div class="hero-stats" role="list" aria-label="Key statistics">
          <div class="hero-stat" role="listitem">
            <strong>Cashflow Forecast</strong>
            <span>See your balance before it's gone</span>
          </div>
          <div class="hero-stat-divider" aria-hidden="true"></div>
          <div class="hero-stat" role="listitem">
            <strong>Pattern Detection</strong>
            <span>Behavioral insights, not just totals</span>
          </div>
          <div class="hero-stat-divider" aria-hidden="true"></div>
          <div class="hero-stat" role="listitem">
            <strong>Health Score</strong>
            <span>Know if you're on track at a glance</span>
          </div>
        </div>
      </div>

      <!-- Dashboard preview mockup -->
      <div class="hero-visual" aria-hidden="true">
        <div class="dashboard-preview">
          <div class="preview-header">
            <div class="preview-logo">FF</div>
            <div class="preview-title">Dashboard</div>
          </div>
          <div class="preview-stats">
            <div class="preview-stat-card">
              <div class="preview-label">INCOME</div>
              <div class="preview-value income">$5,240</div>
            </div>
            <div class="preview-stat-card">
              <div class="preview-label">SPENT</div>
              <div class="preview-value spent">$3,180</div>
            </div>
            <div class="preview-stat-card">
              <div class="preview-label">NET</div>
              <div class="preview-value net">$2,060</div>
            </div>
            <div class="preview-stat-card grade-card">
              <div class="preview-label">HEALTH</div>
              <div class="preview-grade">A</div>
            </div>
          </div>
          <div class="preview-chart">
            <div class="chart-bars">
              <div
                v-for="(bar, i) in chartBars"
                :key="i"
                class="chart-bar"
                :style="{ height: bar + '%' }"
              ></div>
            </div>
            <div class="chart-label">Cashflow Forecast — June 2026</div>
          </div>
          <div class="preview-insights">
            <div class="insight-pill danger">
              <span class="dot red"></span>
              Cashflow risk detected
            </div>
            <div class="insight-pill warning">
              <span class="dot yellow"></span>
              Weekend spend 2.1x weekday
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Features -->
    <section class="features-section" id="features" aria-labelledby="features-title">
      <div class="section-inner">
        <div class="section-label label">WHAT WE BUILT</div>
        <h2 id="features-title" class="section-title">
          A decision-support app,<br />not another CRUD tracker
        </h2>

        <div class="features-grid" role="list">
          <article class="feature-card card" role="listitem" v-for="f in features" :key="f.title">
            <div
              class="feature-icon"
              :style="{ background: f.iconBg, color: f.iconColor }"
              aria-hidden="true"
              v-html="f.icon"
            ></div>
            <h3>{{ f.title }}</h3>
            <p>{{ f.desc }}</p>
          </article>
        </div>
      </div>
    </section>

    <!-- How it works -->
    <section class="how-section" id="how-it-works" aria-labelledby="how-title">
      <div class="section-inner">
        <div class="section-label label">HOW IT WORKS</div>
        <h2 id="how-title" class="section-title">Three steps to financial clarity</h2>
        <div class="steps">
          <div class="step" v-for="(step, i) in steps" :key="step.title">
            <div class="step-number" aria-hidden="true">{{ i + 1 }}</div>
            <div class="step-content">
              <h3>{{ step.title }}</h3>
              <p>{{ step.desc }}</p>
            </div>
            <div v-if="i < steps.length - 1" class="step-connector" aria-hidden="true"></div>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA -->
    <section class="cta-section" aria-labelledby="cta-title">
      <div class="cta-inner">
        <h2 id="cta-title">Ready to take control?</h2>
        <p>Create your account in seconds. No credit card required.</p>
        <router-link to="/login?register=1" class="btn btn-primary btn-lg"
          >Get started free</router-link
        >
      </div>
    </section>

    <!-- Footer -->
    <footer class="landing-footer" role="contentinfo">
      <div class="footer-inner">
        <AppLogo :width="140" :height="32" />
        <p class="muted">Your money, your clarity. No bank sync required.</p>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
  import { ref } from 'vue'
  import AppLogo from '@/components/AppLogo.vue'

  const mobileMenuOpen = ref(false)
  const chartBars = [
    20, 35, 28, 55, 42, 68, 52, 75, 63, 80, 72, 90, 78, 95, 85, 72, 65, 88, 70, 60, 75, 82, 68, 72,
    80, 85, 78, 92, 88, 96,
  ]

  const features = [
    {
      title: 'Smart Cashflow Timeline',
      desc: 'A visual timeline showing income dates, upcoming expenses, and a projected balance curve — "at this pace, you hit $0 by day 24."',
      icon: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>`,
      iconBg: '#e8f0fa',
      iconColor: '#2E6DA4',
    },
    {
      title: 'Recurring Payment Radar',
      desc: 'Track every recurring charge. Grouped by week so you can see that week 2 costs $180 before you spend a dollar actively.',
      icon: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>`,
      iconBg: '#e6f7f1',
      iconColor: '#1A9974',
    },
    {
      title: 'Behavioral Pattern Detection',
      desc: 'Not just "Food: $400." Surface patterns like "you spend 3x more on weekends" or "impulse purchases spike Tuesday–Thursday evenings."',
      icon: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>`,
      iconBg: '#fef6e6',
      iconColor: '#E8A020',
    },
    {
      title: 'Budget Traffic Lights',
      desc: 'Green/yellow/red per category plus a projected end-of-month number. "You are at $280 of $500, but at this rate you will hit $520."',
      icon: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>`,
      iconBg: '#fdecea',
      iconColor: '#C0392B',
    },
    {
      title: 'Insight Engine',
      desc: "Automatically surfaces what matters — spending increases, cashflow risk, unused subscriptions — so you don't have to dig for it.",
      icon: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 3H5a2 2 0 0 0-2 2v4m6-6h10a2 2 0 0 1 2 2v4M9 3v18m0 0h10a2 2 0 0 0 2-2V9M9 21H5a2 2 0 0 1-2-2V9m0 0h18"/></svg>`,
      iconBg: '#e8f0fa',
      iconColor: '#2E6DA4',
    },
    {
      title: 'Health Score',
      desc: 'A single A/B/C grade summarizing savings rate, budget adherence, and recurring cost ratio vs income. Know immediately if you are on track.',
      icon: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>`,
      iconBg: '#e6f7f1',
      iconColor: '#1A9974',
    },
  ]

  const steps = [
    {
      title: 'Add your transactions',
      desc: 'Log income and expenses in seconds. Categorize them as you go or in bulk.',
    },
    {
      title: 'See your patterns emerge',
      desc: 'The insight engine analyzes your data and surfaces behavioral patterns, not just totals.',
    },
    {
      title: 'Make better decisions',
      desc: 'Use the cashflow forecast to know when cash will be tight — before it happens.',
    },
  ]
</script>

<style scoped>
  .landing {
    min-height: 100dvh;
    background: var(--white);
    color: var(--gray-800);
  }

  /* Nav */
  .landing-nav {
    position: sticky;
    top: 0;
    z-index: 200;
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--gray-200);
  }
  .nav-inner {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 32px;
    height: 64px;
    display: flex;
    align-items: center;
    gap: 32px;
  }
  .nav-links {
    display: flex;
    align-items: center;
    gap: 24px;
    margin-left: auto;
  }
  .nav-links a:not(.btn) {
    font-size: 14px;
    color: var(--gray-600);
    text-decoration: none;
    transition: color var(--transition);
  }
  .nav-links a:not(.btn):hover {
    color: var(--navy);
  }
  .nav-signin {
    padding: 8px 16px;
    font-size: 14px;
  }
  .mobile-menu-btn {
    display: none;
    background: none;
    border: none;
    margin-left: auto;
    padding: 8px;
    color: var(--navy);
    cursor: pointer;
    border-radius: var(--radius-sm);
    min-width: 44px;
    min-height: 44px;
    align-items: center;
    justify-content: center;
  }
  .mobile-menu-btn:hover {
    background: var(--gray-100);
  }

  .mobile-menu {
    padding: 12px 20px 16px;
    border-top: 1px solid var(--gray-200);
    background: white;
    display: flex;
    flex-direction: column;
    gap: 0;
  }
  .mobile-nav-links {
    display: flex;
    flex-direction: column;
    margin-bottom: 0;
    padding-bottom: 12px;
    border-bottom: 1px solid #dee2e6;
    margin-bottom: 12px;
  }
  .mobile-nav-links a {
    font-size: 15px;
    font-weight: 500;
    color: #495057 !important;
    padding: 13px 8px;
    border-bottom: 1px solid #dee2e6;
    text-decoration: none !important;
    transition:
      color 180ms ease,
      background 180ms ease;
    border-radius: 6px;
    display: block;
  }
  .mobile-nav-links a:last-child {
    border-bottom: none;
  }
  .mobile-nav-links a:hover {
    color: #1b3a5c !important;
    background: #f2f4f7;
  }

  .mobile-nav-actions {
    display: flex;
    gap: 10px;
    padding-top: 4px;
  }
  .mobile-btn {
    flex: 1;
    justify-content: center;
    text-align: center;
    font-size: 14px;
    padding: 10px 12px;
  }

  /* Hero */
  .hero {
    max-width: 1200px;
    margin: 0 auto;
    padding: 80px 32px 64px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 64px;
    align-items: center;
  }

  .hero-inner {
    display: flex;
    flex-direction: column;
    gap: 24px;
  }

  .hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    font-weight: 500;
    color: var(--teal);
    background: #e6f7f1;
    padding: 6px 14px;
    border-radius: 100px;
    width: fit-content;
  }

  .hero-headline {
    font-size: clamp(36px, 5vw, 56px);
    font-weight: 500;
    line-height: 1.15;
    color: var(--navy);
  }
  .hero-accent {
    font-style: italic;
    color: var(--teal);
  }

  .hero-sub {
    font-size: 17px;
    color: var(--gray-600);
    line-height: 1.7;
    max-width: 520px;
  }

  .hero-actions {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
  }
  .btn-lg {
    padding: 14px 28px;
    font-size: 15px;
  }

  .hero-stats {
    display: flex;
    align-items: flex-start;
    gap: 0;
    padding-top: 8px;
  }
  .hero-stat {
    text-align: left;
    padding: 0 20px;
  }
  .hero-stat:first-child {
    padding-left: 0;
  }
  .hero-stat strong {
    display: block;
    font-size: 14px;
    font-weight: 600;
    color: var(--navy);
    white-space: nowrap;
  }
  .hero-stat span {
    font-size: 11px;
    color: var(--gray-500);
    line-height: 1.4;
    display: block;
    max-width: 120px;
  }
  .hero-stat-divider {
    width: 1px;
    height: 32px;
    background: var(--gray-200);
  }

  /* Dashboard preview */
  .hero-visual {
    position: relative;
  }

  .dashboard-preview {
    background: white;
    border-radius: 16px;
    box-shadow: 0 20px 60px rgba(27, 58, 92, 0.15);
    border: 1px solid var(--gray-200);
    overflow: hidden;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .preview-header {
    display: flex;
    align-items: center;
    gap: 10px;
    padding-bottom: 12px;
    border-bottom: 1px solid var(--gray-100);
  }
  .preview-logo {
    width: 28px;
    height: 28px;
    background: var(--navy);
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 10px;
    font-weight: 700;
    color: white;
    font-family: var(--font-serif);
  }
  .preview-title {
    font-size: 13px;
    font-weight: 600;
    color: var(--navy);
  }

  .preview-stats {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
  }
  .preview-stat-card {
    background: var(--off-white);
    border-radius: 8px;
    padding: 10px 12px;
  }
  .preview-label {
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--gray-500);
    margin-bottom: 4px;
  }
  .preview-value {
    font-size: 16px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
  }
  .preview-value.income {
    color: var(--teal);
  }
  .preview-value.spent {
    color: var(--alert-red);
  }
  .preview-value.net {
    color: var(--navy);
  }
  .grade-card {
    background: var(--navy);
  }
  .grade-card .preview-label {
    color: rgba(255, 255, 255, 0.5);
  }
  .preview-grade {
    font-size: 24px;
    font-weight: 700;
    color: var(--teal);
    font-family: var(--font-serif);
  }

  .preview-chart {
    background: var(--off-white);
    border-radius: 8px;
    padding: 12px;
  }
  .chart-bars {
    display: flex;
    align-items: flex-end;
    gap: 3px;
    height: 60px;
    margin-bottom: 8px;
  }
  .chart-bar {
    flex: 1;
    background: var(--slate-blue);
    border-radius: 2px 2px 0 0;
    opacity: 0.7;
    min-height: 4px;
    transition: opacity var(--transition);
  }
  .chart-bar:last-child {
    opacity: 0.3;
  }
  .chart-label {
    font-size: 10px;
    color: var(--gray-500);
  }

  .preview-insights {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .insight-pill {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 7px 10px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 500;
  }
  .insight-pill.danger {
    background: #fdecea;
    color: var(--alert-red);
  }
  .insight-pill.warning {
    background: #fef6e6;
    color: var(--amber);
  }
  .dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    flex-shrink: 0;
  }
  .dot.red {
    background: var(--alert-red);
  }
  .dot.yellow {
    background: var(--amber);
  }

  /* Features */
  .features-section,
  .how-section,
  .stack-section {
    padding: 80px 32px;
  }
  .features-section {
    background: var(--off-white);
  }
  .stack-section {
    background: var(--off-white);
  }
  .section-inner {
    max-width: 1200px;
    margin: 0 auto;
  }
  .section-label {
    color: var(--slate-blue);
    margin-bottom: 12px;
  }
  .section-title {
    font-size: clamp(28px, 3.5vw, 40px);
    font-weight: 500;
    color: var(--navy);
    margin-bottom: 48px;
    line-height: 1.2;
  }

  .features-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 24px;
  }
  .feature-card {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .feature-icon {
    width: 44px;
    height: 44px;
    border-radius: var(--radius);
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .feature-card h3 {
    font-size: 17px;
    margin: 0;
  }
  .feature-card p {
    font-size: 14px;
    color: var(--gray-600);
    line-height: 1.6;
  }

  /* Steps */
  .steps {
    display: flex;
    flex-direction: column;
    gap: 0;
    max-width: 640px;
  }
  .step {
    display: flex;
    gap: 20px;
    position: relative;
  }
  .step-number {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: var(--navy);
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 600;
    font-size: 14px;
    flex-shrink: 0;
    position: relative;
    z-index: 1;
  }
  .step-content {
    padding-bottom: 32px;
  }
  .step-content h3 {
    font-size: 18px;
    margin-bottom: 6px;
  }
  .step-content p {
    font-size: 14px;
    color: var(--gray-600);
  }
  .step-connector {
    position: absolute;
    left: 17px;
    top: 36px;
    width: 2px;
    height: calc(100% - 36px);
    background: var(--gray-200);
  }

  /* Stack */
  .stack-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
  }
  .stack-item {
    background: white;
    border: 1px solid var(--gray-200);
    border-radius: var(--radius);
    padding: 16px 20px;
  }
  .stack-name {
    font-weight: 600;
    font-size: 14px;
    color: var(--navy);
    margin-bottom: 2px;
  }

  /* CTA */
  .cta-section {
    background: var(--navy);
    padding: 80px 32px;
  }
  .cta-inner {
    max-width: 600px;
    margin: 0 auto;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
  }
  .cta-inner h2 {
    color: white;
    font-size: 36px;
  }
  .cta-inner p {
    color: rgba(255, 255, 255, 0.65);
    font-size: 16px;
  }
  .cta-section .btn-primary {
    background: var(--teal);
  }
  .cta-section .btn-primary:hover {
    background: #168a65;
  }

  /* Footer */
  .landing-footer {
    border-top: 1px solid var(--gray-200);
    padding: 32px;
  }
  .footer-inner {
    max-width: 1200px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    gap: 24px;
    flex-wrap: wrap;
  }

  /* Responsive */
  @media (max-width: 1024px) {
    .features-grid {
      grid-template-columns: repeat(2, 1fr);
    }
    .stack-grid {
      grid-template-columns: repeat(2, 1fr);
    }
  }

  @media (max-width: 768px) {
    .nav-links {
      display: none;
    }
    .mobile-menu-btn {
      display: flex;
    }
    .hero {
      grid-template-columns: 1fr;
      padding: 48px 20px 40px;
      gap: 40px;
    }
    .hero-visual {
      order: -1;
    }
    .features-section,
    .how-section,
    .stack-section,
    .cta-section {
      padding: 56px 20px;
    }
    .features-grid {
      grid-template-columns: 1fr;
    }
    .stack-grid {
      grid-template-columns: repeat(2, 1fr);
    }
    .preview-stats {
      grid-template-columns: repeat(2, 1fr);
    }
  }
</style>
