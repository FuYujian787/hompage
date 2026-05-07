import { ref } from 'vue'

const dataFiles = ['info.json', 'books.json', 'projects.json']

const loadJson = async (path) => {
  const response = await fetch(`/${path}`)
  if (!response.ok) {
    throw new Error(`加载 ${path} 失败`)
  }
  return response.json()
}

export function usePageData() {
  const pageData = ref(null)
  const loading = ref(true)
  const error = ref(null)
  const expandedYears = ref({})

  const fetchData = async () => {
    loading.value = true
    error.value = null
    try {
      const [info, books, projects] = await Promise.all(dataFiles.map(loadJson))
      pageData.value = { ...info, books, projects }
      const state = {}
      projects.sections.forEach((section) => {
        state[section.id] = true
      })
      expandedYears.value = state
    } catch (err) {
      error.value = err.message || '加载失败'
    } finally {
      loading.value = false
    }
  }

  const toggleYear = (id) => {
    expandedYears.value[id] = !expandedYears.value[id]
  }

  return {
    pageData,
    loading,
    error,
    expandedYears,
    fetchData,
    toggleYear
  }
}
