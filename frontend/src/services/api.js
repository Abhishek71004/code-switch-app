import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 70000,
})

const useBrowserHistory = import.meta.env.VITE_HISTORY_MODE === 'local'
const historyKey = 'codeswitch-ai.translation-history.v1'

function readBrowserHistory() {
  const saved = window.localStorage.getItem(historyKey)
  if (!saved) return []
  const history = JSON.parse(saved)
  if (!Array.isArray(history)) throw new Error('Saved translation history is invalid.')
  return history
}

function writeBrowserHistory(history) {
  window.localStorage.setItem(historyKey, JSON.stringify(history))
}

export async function translateText(text, targetLanguage) {
  const { data } = await api.post('/api/translate', { text, target_language: targetLanguage })
  if (useBrowserHistory) {
    const record = {
      id: globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`,
      original_text: data.original_text,
      translated_text: data.translated_text,
      detected_languages: data.detected_languages,
      target_language: data.target_language,
      provider: data.translation_provider,
      processing_time_ms: data.processing_time_ms,
      created_at: new Date().toISOString(),
    }
    writeBrowserHistory([record, ...readBrowserHistory()].slice(0, 100))
  }
  return data
}

export const getHistory = () => useBrowserHistory
  ? Promise.resolve(readBrowserHistory())
  : api.get('/api/history').then((response) => response.data)

export const deleteHistoryEntry = (id) => {
  if (!useBrowserHistory) return api.delete(`/api/history/${id}`).then((response) => response.data)
  writeBrowserHistory(readBrowserHistory().filter((entry) => entry.id !== id))
  return Promise.resolve({ deleted: id })
}

export const clearHistory = () => {
  if (!useBrowserHistory) return api.delete('/api/history').then((response) => response.data)
  writeBrowserHistory([])
  return Promise.resolve({ deleted: 'all' })
}
export const getAnalytics = () => api.get('/api/analytics').then((response) => response.data)
export const getModels = () => api.get('/api/models').then((response) => response.data)
