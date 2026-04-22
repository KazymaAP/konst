/**
 * Утилита для работы с API
 * Централизованная конфигурация API URL и запросов
 */

export const getApiUrl = (): string => {
  const url = import.meta.env.VITE_API_URL
  if (!url) {
    if (import.meta.env.MODE === 'production') {
      throw new Error('VITE_API_URL is required in production')
    }
    // В development используем localhost
    return 'http://localhost:8000'
  }
  return url
}

export const getAuthHeaders = (token: string): HeadersInit => {
  return {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  }
}

export const handleApiError = async (response: Response): Promise<string> => {
  try {
    const data = await response.json()
    return data.detail || `Error ${response.status}`
  } catch {
    return `Error ${response.status}: ${response.statusText}`
  }
}
