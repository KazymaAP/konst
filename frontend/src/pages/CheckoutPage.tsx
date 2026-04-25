import React, { useState } from 'react'
import { getApiUrl } from '../utils/api'
import { useNavigate } from 'react-router-dom'

interface Module {
  id: number
  name: string
  price: number
}

interface User {
  id: number
  token: string
}

interface Props {
  cart: Module[]
  onClearCart: () => void
  user: User
}

interface FormData {
  business_name: string
  contact_telegram: string
  bot_token: string
  wishes: string
}

export default function CheckoutPage({ cart, onClearCart, user }: Props) {
  const [formData, setFormData] = useState<FormData>({
    business_name: '',
    contact_telegram: '',
    bot_token: '',
    wishes: ''
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string>('')
  const navigate = useNavigate()

  const total = cart.reduce((sum, m) => sum + m.price, 0)
  let discount = 0
  if (cart.length >= 5) discount = 20
  else if (cart.length >= 3) discount = 10

  const finalPrice = total * (1 - discount / 100)

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')

    try {
      const apiUrl = getApiUrl()
      
      // Валидировать форму
      if (!formData.business_name || !formData.contact_telegram || !formData.bot_token) {
        setError('Заполните все обязательные поля')
        setLoading(false)
        return
      }

      // Валидировать telegram username (должен начинаться с @)
      if (!formData.contact_telegram.startsWith('@')) {
        setError('Telegram username должен начинаться с @')
        setLoading(false)
        return
      }

      // Валидировать формат bot_token (должен быть в формате: число:строка)
      const tokenParts = formData.bot_token.split(':')
      if (tokenParts.length !== 2 || !tokenParts[0].match(/^\d+$/) || tokenParts[1].length < 20) {
        setError('Неверный формат токена бота. Ожидается формат: 123456789:ABCdef...')
        setLoading(false)
        return
      }

      if (cart.length === 0) {
        setError('Корзина пуста. Добавьте модули в заказ')
        setLoading(false)
        return
      }

      // Создать заказ
      const response = await fetch(`${apiUrl}/api/order`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${user.token}`
        },
        body: JSON.stringify({
          ...formData,
          module_ids: cart.map(m => m.id),
          promocode: null
        })
      })

      if (response.ok) {
        const data = await response.json()
        
        // Открыть ссылку на оплату
        // window.location.href = data.payment_url
        
        // Для тестирования - перейти на профиль
        onClearCart()
        navigate('/orders')
      } else {
        const errData = await response.json()
        setError(errData.detail || 'Ошибка при создании заказа')
      }
    } catch (err) {
      setError('Ошибка: ' + (err as any).message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="checkout-page">
      <div className="checkout-header">
        <h1>✅ Оформление заказа</h1>
        <p>Заполните данные для создания бота</p>
      </div>

      <div className="checkout-content">
        <form onSubmit={handleSubmit} className="checkout-form">
          <div className="form-section">
            <h3>📝 Данные заказа</h3>
            
            <div className="form-group">
              <label htmlFor="business_name">Название бизнеса *</label>
              <input
                id="business_name"
                type="text"
                name="business_name"
                value={formData.business_name}
                onChange={handleInputChange}
                placeholder="Например: Салон красоты 'Мечта'"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="contact_telegram">Ваш Telegram @username *</label>
              <input
                id="contact_telegram"
                type="text"
                name="contact_telegram"
                value={formData.contact_telegram}
                onChange={handleInputChange}
                placeholder="@ваш_юзернейм"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="bot_token">Токен бота от @BotFather *</label>
              <input
                id="bot_token"
                type="password"
                name="bot_token"
                value={formData.bot_token}
                onChange={handleInputChange}
                placeholder="123456:ABCdef..."
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="wishes">Пожелания к боту (опционально)</label>
              <textarea
                id="wishes"
                name="wishes"
                value={formData.wishes}
                onChange={handleInputChange}
                placeholder="Например: добавить свой дизайн, интегрировать платежи..."
                rows={4}
              />
            </div>
          </div>

          {error && <div className="error-message">{error}</div>}

          <button
            type="submit"
            className="checkout-button"
            disabled={loading}
          >
            {loading ? '⏳ Обработка...' : '💳 Создать заказ'}
          </button>
        </form>

        <div className="order-summary-sidebar">
          <h3>📦 Итоговый заказ</h3>
          
          <div className="order-items">
            {cart.map(module => (
              <div key={module.id} className="order-item-detail">
                <span className="item-name">{module.name}</span>
                <span className="item-price">{module.price.toLocaleString()} ₽</span>
              </div>
            ))}
          </div>

          <div className="order-divider"></div>

          <div className="summary-row">
            <span>Сумма:</span>
            <strong>{total.toLocaleString()} ₽</strong>
          </div>
          
          {discount > 0 && (
            <div className="summary-row discount">
              <span>✨ Скидка {discount}%:</span>
              <strong>-{Math.round(total * discount / 100).toLocaleString()} ₽</strong>
            </div>
          )}

          <div className="summary-row total">
            <span>К оплате:</span>
            <strong>{finalPrice.toFixed(0).toLocaleString()} ₽</strong>
          </div>
        </div>
      </div>
    </div>
  )
}
