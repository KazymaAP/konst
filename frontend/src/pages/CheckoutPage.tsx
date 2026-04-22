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
      setError('Ошибка: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="checkout-page">
      <h1>Оформление заказа</h1>

      <div className="checkout-content" style={{ display: 'grid', gridTemplateColumns: '1fr 350px', gap: '24px' }}>
        <form onSubmit={handleSubmit} className="checkout-form">
          <div className="form-group">
            <label>Название вашего бизнеса *</label>
            <input
              type="text"
              name="business_name"
              value={formData.business_name}
              onChange={handleInputChange}
              placeholder="Например: Салон красоты 'Мечта'"
              required
            />
          </div>

          <div className="form-group">
            <label>Ваш Telegram @username *</label>
            <input
              type="text"
              name="contact_telegram"
              value={formData.contact_telegram}
              onChange={handleInputChange}
              placeholder="@ваш_юзернейм"
              required
            />
          </div>

          <div className="form-group">
            <label>Токен бота от @BotFather *</label>
            <input
              type="password"
              name="bot_token"
              value={formData.bot_token}
              onChange={handleInputChange}
              placeholder="123456:ABCdef..."
              required
            />
          </div>

          <div className="form-group">
            <label>Пожелания (опционально)</label>
            <textarea
              name="wishes"
              value={formData.wishes}
              onChange={handleInputChange}
              placeholder="Например: добавить свой дизайн, интегрировать платежи..."
              rows={4}
              style={{ fontFamily: 'inherit', padding: '12px', borderRadius: '8px', border: '1px solid #334155', background: 'rgba(30, 41, 59, 0.5)', color: '#cbd5e1', fontSize: '14px', transition: 'all 0.3s' }}
            />
          </div>

          {error && <div className="error-message">{error}</div>}

          <button
            type="submit"
            className="checkout-button"
            disabled={loading}
          >
            {loading ? 'Обработка...' : 'Создать заказ'}
          </button>
        </form>

        <div className="cart-summary">
          <h3>Ваш заказ</h3>
          
          <div style={{ marginBottom: '15px' }}>
            {cart.map(module => (
              <div key={module.id} className="order-item-detail">
                <span>{module.name}</span>
                <span>{module.price.toLocaleString()} ₽</span>
              </div>
            ))}
          </div>

          <div className="summary-row">
            <span>Сумма:</span>
            <strong>{total.toLocaleString()} ₽</strong>
          </div>
          
          {discount > 0 && (
            <div className="summary-row discount">
              <span>Скидка {discount}%:</span>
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
