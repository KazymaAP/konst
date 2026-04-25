import React, { useState, useEffect } from 'react'
import { getApiUrl, getAuthHeaders, handleApiError } from '../utils/api'
import { useNavigate } from 'react-router-dom'

interface Module {
  id: number
  name: string
  category: string
  description: string
  price: number
  active: boolean
}

interface User {
  id: number
  token: string
}

interface Props {
  cart: Module[]
  onAddToCart: (module: Module) => void
  user: User
}

export default function CatalogPage({ cart, onAddToCart, user }: Props) {
  const [modules, setModules] = useState<Module[]>([])
  const [categories, setCategories] = useState<string[]>([])
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const navigate = useNavigate()

  useEffect(() => {
    const fetchModules = async () => {
      try {
        setError(null)
        const apiUrl = getApiUrl()
        const params = new URLSearchParams()
        if (selectedCategory) params.append('category', selectedCategory)
        if (search) params.append('search', search)

        const response = await fetch(`${apiUrl}/api/catalog?${params}`, {
          headers: getAuthHeaders(user.token)
        })
        
        if (response.ok) {
          const data = await response.json()
          setModules(data.modules)
          
          // Получить уникальные категории
          const cats: any[] = [...new Set(data.modules.map((m: Module) => m.category))]
          setCategories(cats as string[])
        } else {
          setError('Ошибка загрузки каталога')
        }
      } catch (err) {
        console.error('Ошибка загрузки каталога:', err)
        setError('Ошибка подключения к серверу')
      } finally {
        setLoading(false)
      }
    }

    fetchModules()
  }, [selectedCategory, search, user.token])

  const isInCart = (moduleId: number) => cart.some(m => m.id === moduleId)

  if (loading) return <div className="loading">Загрузка каталога...</div>

  if (error) return <div className="error-message">{error}</div>

  return (
    <div className="catalog-page">
      <div className="catalog-header">
        <h1>🤖 Конструктор Telegram-ботов</h1>
        <p>Выберите модули и создайте идеальный бот для вашего бизнеса</p>
      </div>

      <div className="catalog-filters">
        <input
          type="text"
          placeholder="🔍 Поиск модулей..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="search-input"
        />
      </div>

      <div className="catalog-categories">
        <button
          className={`category-btn ${selectedCategory === null ? 'active' : ''}`}
          onClick={() => setSelectedCategory(null)}
        >
          ✨ Все модули
        </button>
        {categories.map(cat => (
          <button
            key={cat}
            className={`category-btn ${selectedCategory === cat ? 'active' : ''}`}
            onClick={() => setSelectedCategory(cat)}
          >
            {cat}
          </button>
        ))}
      </div>

      <div className="modules-grid">
        {modules.map(module => (
          <div key={module.id} className="module-card">
            <div className="module-header">
              <h3>{module.name}</h3>
              <span className="category-badge">{module.category}</span>
            </div>
            
            <p className="module-description">{module.description}</p>
            
            <div className="module-footer">
              <div className="module-price">
                <span className="price-label">Цена:</span>
                <strong className="price-value">{module.price} ₽</strong>
              </div>
              
              <button
                className={`add-btn ${isInCart(module.id) ? 'in-cart' : ''}`}
                onClick={() => onAddToCart(module)}
              >
                {isInCart(module.id) ? '✅ В корзине' : '➕ Добавить'}
              </button>
            </div>
          </div>
        ))}
      </div>

      {modules.length === 0 && (
        <div className="empty-catalog">
          <p>📭 Модули не найдены</p>
        </div>
      )}

      {cart.length > 0 && (
        <div className="cart-summary">
          <span className="summary-text">📦 В корзине: <strong>{cart.length}</strong> модулей на сумму <strong>{cart.reduce((sum, m) => sum + m.price, 0)} ₽</strong></span>
          <button
            className="checkout-btn"
            onClick={() => navigate('/checkout')}
          >
            Перейти к оформлению →
          </button>
        </div>
      )}
    </div>
  )
}
