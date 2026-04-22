import { useState, useEffect } from 'react'
import { getApiUrl } from '../utils/api'

interface FAQ {
  id: number
  category: string
  question: string
  answer: string
}

export default function FaqPage() {
  const [faqs, setFaqs] = useState<FAQ[]>([])
  const [categories, setCategories] = useState<string[]>([])
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string>('')

  useEffect(() => {
    const fetchFaqs = async () => {
      try {
        const apiUrl = getApiUrl()
        
        const response = await fetch(`${apiUrl}/api/faq`, {
          headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        })

        if (response.ok) {
          const data = await response.json()
          setFaqs(data.faq_items || [])
          const cats: any[] = [...new Set((data.faq_items || []).map((f: FAQ) => f.category))]
          setCategories(cats as string[])
        } else {
          // Fallback на локальные данные
          const mockFaqs: FAQ[] = [
            {
              id: 1,
              category: 'Общие вопросы',
              question: 'Как выбрать нужные модули?',
              answer: 'Выберите модули из каталога в зависимости от функций, которые вам нужны'
            },
            {
              id: 2,
              category: 'Оплата',
              question: 'Какие способы оплаты доступны?',
              answer: 'Мы принимаем платежи через ЮКассу: карты, электронные кошельки'
            },
            {
              id: 3,
              category: 'Техническая поддержка',
              question: 'Как получить помощь?',
              answer: 'Напишите в чат поддержки или на email: support@example.com'
            }
          ]
          setFaqs(mockFaqs)
          setCategories([...new Set(mockFaqs.map(f => f.category))])
        }
      } catch (err) {
        console.error('Ошибка загрузки FAQ:', err)
        // Использовать локальные данные как fallback
        const mockFaqs: FAQ[] = [
          {
            id: 1,
            category: 'Общие вопросы',
            question: 'Как выбрать нужные модули?',
            answer: 'Выберите модули из каталога в зависимости от функций, которые вам нужны'
          },
          {
            id: 2,
            category: 'Оплата',
            question: 'Какие способы оплаты доступны?',
            answer: 'Мы принимаем платежи через ЮКассу: карты, электронные кошельки'
          }
        ]
        setFaqs(mockFaqs)
        setCategories([...new Set(mockFaqs.map(f => f.category))])
      } finally {
        setLoading(false)
      }
    }

    fetchFaqs()
  }, [])

  const [expanded, setExpanded] = useState<number | null>(null)

  const toggleExpand = (id: number) => {
    setExpanded(expanded === id ? null : id)
  }

  const filtered = faqs.filter(faq => {
    const matchCategory = !selectedCategory || faq.category === selectedCategory
    const matchSearch = !search || 
      faq.question.toLowerCase().includes(search.toLowerCase()) ||
      faq.answer.toLowerCase().includes(search.toLowerCase())
    return matchCategory && matchSearch
  })

  if (loading) return <div className="loading">Загрузка...</div>
  if (error) return <div className="error-message">{error}</div>

  return (
    <div className="faq-page">
      <h1>Часто задаваемые вопросы</h1>

      <input
        type="text"
        placeholder="Поиск по вопросам..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        className="search-input"
        style={{ marginBottom: '20px' }}
      />

      <div className="catalog-categories" style={{ marginBottom: '30px' }}>
        <button
          className={`category-btn ${selectedCategory === null ? 'active' : ''}`}
          onClick={() => setSelectedCategory(null)}
        >
          Все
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

      <div className="faq-container">
        {filtered.map(faq => (
          <div 
            key={faq.id} 
            className={`faq-item ${expanded === faq.id ? 'active' : ''}`}
          >
            <div 
              className="faq-question"
              onClick={() => toggleExpand(faq.id)}
            >
              <span>{faq.question}</span>
              <span className="faq-icon">▼</span>
            </div>
            <div className="faq-answer">
              {faq.answer}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
