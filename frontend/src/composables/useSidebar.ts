import { ref } from 'vue'

const isCollapsed = ref(localStorage.getItem('ff_sidebar') === 'collapsed')

export function useSidebar() {
  function toggle() {
    isCollapsed.value = !isCollapsed.value
    localStorage.setItem('ff_sidebar', isCollapsed.value ? 'collapsed' : 'expanded')
  }
  return { isCollapsed, toggle }
}
